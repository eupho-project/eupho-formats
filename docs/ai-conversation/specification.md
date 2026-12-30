# 一轮 AI 对话的数据模型

ACF v1 是开发中的实现基线，不是模型请求、审计日志或可执行指令。下述语义、[附件约束](attachments.md)和 [JSON Schema 2020-12](../../schemas/ai-conversation/v1/turn.schema.json) 共同定义一份有效原件。字段约束的机器定义以 Schema 为准；引用、时间、位置等跨字段条件也须验证。

## 消息与身份

一份原件是单个 JSON 对象（UTF-8，无 BOM、重复键、非有限数、NUL 或孤立代理项）。除标 ? 的字段外均必填；未列字段拒绝；可选字段无值时省略，不使用 null。列表按事件出现顺序；时间相同以列表位置为准，不用时间推断父子关系。所有 id 是非空不透明的字符串，至多 256 个字符，不是文件名。时间用 RFC 3339 UTC `Z`，小数秒最多 6 位，取真实事件时间，不能用上传时间补造。

- 根：`schema_version:1, platform, conversation, turn, messages, assets`。platform 为小写英文 snake_case 来源平台，如 `dsh`。
- conversation：`id, title?, project?, forked_from?`，后者为源会话 id；项目只记显示名，不含绝对路径。标题和项目是当时快照，不参与身份。来源实例内会话 ID 唯一。跨实例合并须保留来源命名空间。
- turn：`id, interaction_type, status, started_at, ended_at`。id 在会话内唯一。interaction_type 取 `interactive | goal | scheduled | automation | subagent`；status 取 `completed | interrupted | failed`。起止为首个纳入事件至结束事件，允许相等，包含消息时间；这段跨度不是用户工作时长。先收齐一轮再封存，后续回答/重新生成另起一轮。
- messages：至少一条。每项 `id, role, created_at, parts, parent_id?, replaces_id?, model?, interrupted?`。role 为 `user | assistant`，model 为 `{name, provider?}`。消息 id 在来源内唯一，parent_id 指向所回复消息，replaces_id 标记修改或替代，均可指向其他轮次，禁止自指和环。分叉只写新增部分；没有可靠关系则省略。保留中断前可见内容并设 interrupted 为 true；不可把工具、隐藏推理、注入或记忆当正文。原始采集内容只追加，消息编辑使用新 ID。
- parts：至少一个，按原顺序混排。文字 `{type:"text",text}` 非空；结构化块 `{type:"data",data}` 中 data 是 JSON 对象；附件 `{type,asset_id}` 的 type 取 `image | audio | video | file`。同一附件可重复引用，图、音、视频应与对应 MIME 主类型一致。不要自动解引用正文中的路径和链接。

根字段 `assets` 的定义与位置限制见[附件与引用](attachments.md)。如果消息时间相同，不能按 ID 重新排序。`interrupted` 表明已有部分输出，并不表示可以恢复模型执行。

## 兼容、隐私与限制

版本 1 严格读取；同一版本仅勘误，新增必需语义、字段或枚举发新主版本。读取未知版本须停止，不降级或改写历史。生产者对同一目标与来源使用稳定的轮次身份；同一轮的不同字节不是重试。任意文档均按不可信数据处理，读取不授予其他资源访问权。历史数据不保证祖先都可用，查不到关系时不得推断；聚合端跨轮检查同 ID 冲突及环。每一轮独立可读，不需要其他轮次才可还原消息的顺序。

## 设计取舍

稳定的归档层要服务多个平台，不能只有模型请求或只留最新分支。消息块借鉴 [Open Responses](https://www.openresponses.org/specification) 和 [A2A Part](https://github.com/a2aproject/A2A/blob/bdd9c9edfaeb11c33714fee059bd73c65ddda4d9/specification/a2a.proto#L224)，不宣称线协议兼容。按轮封存避免不可变会话快照增量重复；独立媒体比内联 Base64 更适合重试和权限隔离，但允许已传附件暂未关联到正文。完整性由采集方及读取方分别核对，不提供跨原件事务。先升级读端再写新版本；回退仅停写新版本、保留原件，不覆盖旧 ID。
