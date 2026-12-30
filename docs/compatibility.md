# 格式版本与兼容性

仓库的 `0.1.0` 是一组文件的开发版本，不等同于每种数据格式的主版本。`dev` 是开发快照，不是正式发布。HTTP 版本、采集器版本和处理器版本也都独立演进。

| 标识 | 说明 | 维护方 |
| --- | --- | --- |
| `schema_version: 1` | 一轮 [AI 对话](ai-conversation/specification.md) 的结构和语义 | Eupho Formats |
| `acf.turn.v1` | [Eupho 原件映射](ai-conversation/eupho-mapping.md)中使用的格式标识 | Eupho Formats |
| `acf.message.v1` | 处理后生成的记录格式，不是对话原件 | [Eupho AI Conversation](https://github.com/eupho-project/eupho-ai-conversation) |

## 引用和升级

面向读者的导航可使用文档站的稳定入口；程序依赖、验证器和测试向量固定到同一完整提交。不要用浮动分支、仓库改名或部署日期推断协议兼容性。每种格式遵守自己的兼容规则；例如 ACF v1 严格拒绝未声明字段。

需要发布不兼容版本时保留旧版定义与样本，列出可无损迁移的部分和不可恢复的缺口。先让读端能识别新标识，再逐步开放写入。回退时停止新版本写入，不能将已生成的内容重标为旧版或覆盖旧原件。已有正式标签不得移动。
