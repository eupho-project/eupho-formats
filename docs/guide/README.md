# Eupho Formats

这里收录由不同采集器、处理器和应用共同使用的数据格式。**使用 Eupho 不需要先在这里登记格式。** 一款应用可以使用自己的内部数据结构；只有需要不同实现交换同一种数据时，才需要共同遵守一套字段和语义。

## 从一轮对话开始

| 我想做什么 | 从哪里开始 |
| --- | --- |
| 用合成样例验证读写器 | [AI 对话概览与本地验证](../ai-conversation/README.md) |
| 把其他 AI 平台接进来 | [消息与轮次](../ai-conversation/specification.md) · [附件与缺失情况](../ai-conversation/attachments.md) |
| 离线交换原件 | [ZIP 归档](../ai-conversation/archive.md) |
| 把原件送入 Eupho | [Eupho 映射](../ai-conversation/eupho-mapping.md) |
| 维护或引入其他格式 | [通用约定](../conventions.md) · [兼容性](../compatibility.md) · [贡献指南](../CONTRIBUTING.md) |

## 与其他项目的分工

[Tenon](https://eupho-project.github.io/docs/tenon/) 负责模块如何运行，[Eupho Core](https://eupho-project.github.io/docs/eupho/) 负责原件、任务、记录和权限的流转。本项目维护具体格式，提供可验证的样例，不定义服务器 API，不分配权限，也不要求改造 Core。当前只收录 AI 对话；这不限制其他业务类型接入。
