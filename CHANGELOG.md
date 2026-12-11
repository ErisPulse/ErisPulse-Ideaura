# 更新日志

## [4.3.7] - 2026-12-11

- 声明 `min_sdk_version = "2.7.1"`：ErisPulse 低于该版本时加载期报错并跳过本适配器。

## [4.3.6] - 2026/12/11

- 异常路径不再静默吞掉：WS 断线/启动超时/坏 connack/非法 JSON 帧、关闭清理与时间戳解析失败均按级别留痕（可重试 debug、失败 warning/error 带账户上下文），行为与失败响应不变；握手/HTTP 超时与文件大小上限参数集中为类常量。

## [4.3.5] - 2026/12/09

- 包目录由 `IdeauraAdapter` 更名为 `AllonsAdapter`，与仓库名去 `ErisPulse-` 前缀一致。entry-point 平台注册名 `ideaura` 不变，模块路径改为 `AllonsAdapter:IdeauraAdapter`；适配器类名 `IdeauraAdapter`、配置节 `[IdeauraAdapter.*]` 与事件/动作行为均不变。
- 旧包名 `IdeauraAdapter` 保留为兼容垫片，作为独立顶层包继续随 wheel 打包：`from IdeauraAdapter import IdeauraAdapter`、`from IdeauraAdapter.Core import ...` 等旧导入路径仍可用，且与新包指向同一对象；导入旧包时发出 `DeprecationWarning`，下个大版本移除。
- 迁移指引：`from IdeauraAdapter import IdeauraAdapter` → `from AllonsAdapter import IdeauraAdapter`；`IdeauraAdapter.Core` / `IdeauraAdapter.Converter` → `AllonsAdapter.Core` / `AllonsAdapter.Converter`。

## [4.3.4] - 2026/12/09

- 新增全局配置开关 `strict_detail_type`（默认 `false`，纯文本描述）。开启后 topic 话题消息事件 `detail_type` 由 `group` 改为 `channel`；`group_id`、`channel_id` 字段取值不变，chatroom 与私聊不受影响。开关在适配器构造转换器时读取一次，修改后需重启生效。默认关闭保持旧行为，旧下游零影响。

## [4.3.3] - 2026/12/09

- topic 话题消息事件新增 `channel_id` 字段，与 `group_id` 同为 topic_id；chatroom 消息不产生该字段。纯增量变更：`detail_type`、`group_id` 等既有字段取值与语义不变，旧下游零影响。