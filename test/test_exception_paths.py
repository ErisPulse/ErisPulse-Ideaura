"""异常路径契约：断线重连留痕、启动超时失败响应、坏 JSON/坏 connack 软降级、关闭清理失败留痕不崩溃。"""

import asyncio
import logging
import types

import pytest

import AllonsAdapter.Core as core
from AllonsAdapter.Core import IdeauraAdapter
from AllonsAdapter.Converter import IdeauraConverter
from ErisPulse.Core.Bases.websocket import WSMessage


def make_adapter():
    adapter = IdeauraAdapter.__new__(IdeauraAdapter)
    adapter.logger = logging.getLogger("allons-exc-test")
    adapter._running = True
    adapter._runtime_state = {}
    adapter._get_global_config = lambda: types.SimpleNamespace(
        base_url="http://stub", ws_url="ws://stub", reconnect_delay=0.01, heartbeat_interval=30
    )

    async def emit_meta(*args, **kwargs):
        return None

    adapter.emit_meta = emit_meta
    return adapter


def patch_sleep(monkeypatch, adapter, stop_after):
    delays = []

    async def fake_sleep(delay):
        delays.append(delay)
        if len(delays) >= stop_after:
            adapter._running = False

    monkeypatch.setattr(core.asyncio, "sleep", fake_sleep)
    return delays


@pytest.mark.asyncio
async def test_ws_disconnect_logs_and_reconnects(monkeypatch, caplog):
    """断线：ws_connect 抛 ConnectionError → error 留痕并按退避重连，不崩溃。"""
    adapter = make_adapter()
    attempts = []

    async def fake_inbox(name, account):
        state = adapter._get_state(name)
        state["internal_token"] = "stub"
        state["inbox_topic"] = "topic"

    adapter._get_inbox_topic = fake_inbox

    async def fake_ws_connect(url, **kwargs):
        attempts.append(url)
        raise ConnectionError("stub refuse")

    monkeypatch.setattr(core, "client", types.SimpleNamespace(ws_connect=fake_ws_connect))
    delays = patch_sleep(monkeypatch, adapter, stop_after=2)

    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(
            adapter._connect_websocket("bot", types.SimpleNamespace(token="t")), timeout=5
        )

    assert len(attempts) == 2
    assert len(delays) == 2
    assert any(r.levelno == logging.ERROR and "WS 错误" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_start_account_timeout_logs_failure(monkeypatch, caplog):
    """超时：启动阶段 HTTP 超时 → error 留痕（含账户名），不向外抛异常。"""
    adapter = make_adapter()

    async def fake_get(url, **kwargs):
        raise asyncio.TimeoutError()

    monkeypatch.setattr(core, "client", types.SimpleNamespace(get=fake_get))

    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(
            adapter._start_account("bot", types.SimpleNamespace(token="t")), timeout=5
        )

    assert any(
        r.levelno == logging.ERROR and "启动失败" in r.message and "bot" in r.message
        for r in caplog.records
    )


class FakeWS:
    def __init__(self, messages):
        self.messages = list(messages)
        self.closed = False

    async def receive(self):
        if self.messages:
            return self.messages.pop(0)
        return types.SimpleNamespace(type=WSMessage.CLOSE, data=None)

    async def send_json(self, data):
        return None

    async def close(self):
        self.closed = True


@pytest.mark.asyncio
async def test_receive_loop_bad_json_warns_and_continues(caplog):
    """坏响应：非法 JSON 帧 → warning 留痕，循环继续直至 CLOSE，不崩溃。"""
    adapter = make_adapter()
    ws = FakeWS([
        types.SimpleNamespace(type=WSMessage.TEXT, data="not-json"),
        types.SimpleNamespace(type=WSMessage.CLOSE, data=None),
    ])

    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(adapter._receive_loop("bot", ws), timeout=5)

    assert any(r.levelno == logging.WARNING and "无效的 JSON" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_bad_connack_logs_and_reconnects(monkeypatch, caplog):
    """坏响应：connack returnCode 非 0 → error 留痕并进入重连退避。"""
    adapter = make_adapter()

    async def fake_inbox(name, account):
        state = adapter._get_state(name)
        state["internal_token"] = "stub"
        state["inbox_topic"] = "topic"

    adapter._get_inbox_topic = fake_inbox

    async def fake_ws_connect(url, **kwargs):
        return FakeWS([
            types.SimpleNamespace(
                type=WSMessage.TEXT, data='{"type":"connack","returnCode":1}'
            ),
        ])

    monkeypatch.setattr(core, "client", types.SimpleNamespace(ws_connect=fake_ws_connect))
    patch_sleep(monkeypatch, adapter, stop_after=1)

    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(
            adapter._connect_websocket("bot", types.SimpleNamespace(token="t")), timeout=5
        )

    assert any(r.levelno == logging.ERROR and "WS 错误" in r.message for r in caplog.records)


@pytest.mark.asyncio
async def test_shutdown_cleanup_failures_logged_not_raised(monkeypatch, caplog):
    """关闭清理：元事件/WS close/注销失败均 debug 留痕，任务仍被取消，不崩溃。"""
    adapter = make_adapter()

    async def bad_emit(*args, **kwargs):
        raise RuntimeError("stub emit fail")

    adapter.emit_meta = bad_emit

    class BadWS:
        closed = False

        async def close(self):
            raise OSError("stub close fail")

    async def idle():
        await asyncio.sleep(3600)

    hb = asyncio.create_task(idle())
    rx = asyncio.create_task(idle())
    adapter._runtime_state["bot"] = {
        "user_id": "u1",
        "heartbeat_task": hb,
        "receive_task": rx,
        "ws_session": BadWS(),
    }

    def bad_unregister(platform):
        raise RuntimeError("stub unregister fail")

    monkeypatch.setattr(core, "unregister_platform_event_methods", bad_unregister)

    with caplog.at_level(logging.DEBUG):
        await asyncio.wait_for(adapter.shutdown(), timeout=5)
    await asyncio.gather(hb, rx, return_exceptions=True)

    assert hb.cancelled() and rx.cancelled()
    messages = [r.message for r in caplog.records if r.levelno == logging.DEBUG]
    assert any("disconnect 元事件失败" in m for m in messages)
    assert any("关闭 WS 会话失败" in m for m in messages)
    assert any("注销" in m for m in messages)


def test_converter_bad_timestamp_falls_back_with_debug(caplog):
    """坏响应：无法解析的时间戳 → debug 留痕并回退当前时间。"""
    converter = IdeauraConverter()
    converter.logger = logging.getLogger("allons-converter-test")
    with caplog.at_level(logging.DEBUG):
        result = converter._parse_time("not-a-timestamp")
    assert isinstance(result, float)
    assert any(r.levelno == logging.DEBUG and "时间戳解析失败" in r.message for r in caplog.records)