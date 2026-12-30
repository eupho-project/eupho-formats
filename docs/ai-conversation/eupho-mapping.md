# AI 对话到 Eupho 的映射

适用于 ACF v1 与 Eupho HTTP `dev0-3`。本页约定原件及引用，身份认证、实例选择和上传协议以 [Eupho Core 文档](https://eupho-project.github.io/docs/eupho/) 为准。非 Eupho 读写端可以直接采用 [ZIP 交换](archive.md)。

## 写入原件

`type=ai_conversation`、`format=acf.turn.v1`、`media_type=application/json`；`source_type=ai_assistant`，source_id 是采集端持久化的逻辑来源 UUIDv7。采集设备身份另存。附件单独作为 `ai_attachment`（用户）或 `ai_generated_asset`（助手），format 为 null，媒体类型按字节来源声明，不作生活录音等采集输入。每条附件的事件时间指在对话中的首次发送或交付，不推断原内容发生时间。以相同目标、来源、来源角色、质量、媒体类型和字节摘要复用已核验原件。先传附件，对话中只能引用已确认的原件或明确不可用的占位。禁止相对路径。映射时对话起点为 turn.started_at；为覆盖末条瞬时事件，原件的排他终点为 turn.ended_at 加 1 毫秒。数据嵌入不得用 Base64 代替附件。

例如当本轮结束于 `2026-01-02T00:00:03.000Z`，排他终点填写 `2026-01-02T00:00:03.001Z`。这不改变 JSON 中消息或轮次的时间。

## 派生记录

处理器仅消费本轮 JSON，不读附件。输出 `ai_message`，观察证据 `observed`，时间为各消息 created_at，结束为 null。保留来源、会话、轮次、消息关系和有序内容；长文可按 UTF-8 预算无损分段并记录段号。普通查看器可通过文本正文辨识发言人和附件类型；应用读取附件仍需独立原件权限。超出处理器限额时明确拒绝，不发布截断前缀。记录只是派生视图，不以重传原件重建用户删改过的记录。

`acf.message.v1` 的具体输出 Schema、分段和实现上限由[对话处理器](https://github.com/eupho-project/eupho-ai-conversation)维护。采集插件使用公开 HTTP 通道，不需要 Core 安装插件；是否生成可读记录取决于首次收件时处理器是否匹配、在线并获得用户授权。普通阅读使用现有记录应用。

## 适用基线

外部契约固定 [Core ba2eef7 / dev0-3](https://github.com/eupho-project/eupho-server/blob/ba2eef7ccc580b173d828a141e44458f64294866/docs/api/raw-data.md) 和[单任务原件读取](https://github.com/eupho-project/eupho-server/blob/ba2eef7ccc580b173d828a141e44458f64294866/docs/protocol/task-context.md)。Eupho 官方命名空间不用于本试行格式。除 JSON 字段形状外，不要求对话 JSON 文本规范化；重试必须使用首次封存的真实字节而非重新序列化的等价对象。
