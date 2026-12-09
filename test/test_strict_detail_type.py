"""strict_detail_type 开关：topic 消息 detail_type 语义契约。

默认 False 保持 group；True 时 topic 消息 detail_type=channel，
group_id/channel_id 字段取值不变；chatroom 与私聊不受影响。
"""

from IdeauraAdapter.Converter import IdeauraConverter


def _convert(data, strict=None):
    if strict is None:
        converter = IdeauraConverter()
    else:
        converter = IdeauraConverter(strict_detail_type=strict)
    return converter.convert(data)


def _topic_data():
    return {
        "source_type": "topic",
        "topic_id": "t1",
        "message_type": "normal",
        "id": "m1",
        "user_id": "u1",
        "content": "hi",
    }


def test_default_constructor_keeps_group_detail_type():
    ev = _convert(_topic_data())
    assert ev["type"] == "message"
    assert ev["detail_type"] == "group"


def test_strict_false_keeps_group_detail_type():
    ev = _convert(_topic_data(), strict=False)
    assert ev["detail_type"] == "group"


def test_strict_true_topic_channel_detail_type():
    ev = _convert(_topic_data(), strict=True)
    assert ev["type"] == "message"
    assert ev["detail_type"] == "channel"
    assert ev["group_id"] == "t1"
    assert ev["channel_id"] == "t1"


def test_strict_true_chatroom_unaffected():
    ev = _convert({
        "source_type": "chatroom",
        "message_type": "normal",
        "id": "m2",
        "user_id": "u1",
        "content": "hi",
    }, strict=True)
    assert ev["detail_type"] == "group"
    assert ev["group_id"] == "chatroom"
    assert "channel_id" not in ev


def test_strict_true_private_unaffected():
    ev = _convert({
        "source_type": "private",
        "message_type": "normal",
        "id": "m3",
        "sender_id": "u1",
        "receiver_id": "u2",
        "content": "hi",
    }, strict=True)
    assert ev["detail_type"] == "private"
    assert "group_id" not in ev
    assert "channel_id" not in ev


def test_config_field_default_false():
    from IdeauraAdapter.Core import IdeauraConfig

    assert IdeauraConfig().strict_detail_type is False