# Eupho Formats

Eupho 生态的公共数据格式、JSON Schema、合成向量与参考校验器。这里不是接入许可或强制注册中心；第三方可以自行定义格式。当前 `dev` 为开发快照，尚无正式发布。

| 我要做什么 | 入口 |
| --- | --- |
| 了解范围与演进 | [格式导览](docs/guide/README.md) · [通用约定](docs/conventions.md) · [版本兼容](docs/compatibility.md) |
| 读写 AI 对话 | [快速示例](docs/ai-conversation/README.md) · [ACF v1](docs/ai-conversation/specification.md) · [附件](docs/ai-conversation/attachments.md) |
| 接入已有软件 | [Eupho 映射](docs/ai-conversation/eupho-mapping.md) · [ZIP 交换](docs/ai-conversation/archive.md) |
| 运行验证 | [Schema](schemas/ai-conversation/v1/turn.schema.json) · [向量](examples/ai-conversation/v1/turn.json) · [测试](tests/test_acf.py) |

```sh
uv run --no-project --with jsonschema==4.25.1 python -B -m unittest discover -s tests -v
```

[参与标准制定](docs/CONTRIBUTING.md) · [文档站](https://eupho-project.github.io/docs/) · [DSH 采集插件](https://github.com/eupho-project/dsh-eupho-collector) · [Eupho 处理器](https://github.com/eupho-project/eupho-ai-conversation)

## 许可证

本项目采用 [Apache License 2.0](LICENSE)。第三方依赖适用各自的许可。
