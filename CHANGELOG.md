# 更新日志

## [4.3.4] - 2026/12/09

- 新增全局配置开关 `strict_detail_type`（默认 `false`，纯文本描述）。开启后 topic 话题消息事件 `detail_type` 由 `group` 改为 `channel`；`group_id`、`channel_id` 字段取值不变，chatroom 与私聊不受影响。开关在适配器构造转换器时读取一次，修改后需重启生效。默认关闭保持旧行为，旧下游零影响。

## [4.3.3] - 2026/12/09

- topic 话题消息事件新增 `channel_id` 字段，与 `group_id` 同为 topic_id；chatroom 消息不产生该字段。纯增量变更：`detail_type`、`group_id` 等既有字段取值与语义不变，旧下游零影响。