"""消息事件的 channel_id / group_id 字段契约。

topic 话题消息：group_id 与 channel_id 同为 topic_id；
chatroom 消息保持 group_id="chatroom"，不产生 channel_id。
"""

from IdeauraAdapter.Converter import IdeauraConverter


def _convert(data):
    return IdeauraConverter().convert(data)


def test_topic_message_has_channel_id():
    event = _convert({
        "source_type": "topic",
        "topic_id": "t1",
        "message_type": "normal",
        "id": "m1",
        "user_id": "u1",
        "content": "hi",
    })
    assert event is not None
    assert event["type"] == "message"
    assert event["detail_type"] == "group"
    assert event["group_id"] == "t1"
    assert event["channel_id"] == "t1"


def test_topic_message_camel_case_topic_id():
    event = _convert({
        "sourceType": "topic",
        "topicId": 42,
        "messageType": "normal",
        "id": "m2",
        "userId": "u1",
        "content": "hi",
    })
    assert event is not None
    assert event["group_id"] == "42"
    assert event["channel_id"] == "42"


def test_chatroom_message_keeps_group_id_without_channel_id():
    event = _convert({
        "source_type": "chatroom",
        "message_type": "normal",
        "id": "m3",
        "user_id": "u1",
        "content": "hi",
    })
    assert event is not None
    assert event["detail_type"] == "group"
    assert event["group_id"] == "chatroom"
    assert "channel_id" not in event


def test_topic_without_topic_id_omits_channel_id():
    event = _convert({
        "source_type": "topic",
        "message_type": "normal",
        "id": "m4",
        "user_id": "u1",
        "content": "hi",
    })
    assert event is not None
    assert event["group_id"] == "chatroom"
    assert "channel_id" not in event


def test_private_message_has_no_channel_fields():
    event = _convert({
        "source_type": "private",
        "message_type": "normal",
        "id": "m5",
        "sender_id": "u1",
        "receiver_id": "u2",
        "content": "hi",
    })
    assert event is not None
    assert event["detail_type"] == "private"
    assert "group_id" not in event
    assert "channel_id" not in event