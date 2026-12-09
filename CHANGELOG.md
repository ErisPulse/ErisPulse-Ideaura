# 更新日志

## [4.3.3] - 2026/12/09

- topic 话题消息事件新增 `channel_id` 字段，与 `group_id` 同为 topic_id；chatroom 消息不产生该字段。纯增量变更：`detail_type`、`group_id` 等既有字段取值与语义不变，旧下游零影响。