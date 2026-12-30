# AI 对话的附件与引用

ACF v1 使用消息中的 `asset_id` 连接本轮的 `assets` 清单。正文中的网址和本地路径不是附件引用。若两条消息引用同一图片，保留两处内容块，清单只需一项。不要用文件名识别内容。

## 附件字段

- assets：无附件时 `[]`。每项 `id, origin, quality, location, name?, media_type?, size_bytes?, sha256?`。id 在原件内唯一，与引用集合完全一致。origin 为 `user | assistant`（来源，不一定是当前引用者）；quality 为 `original | normalized | preview | unknown`。name 是安全显示名，不含目录。可用附件必须有小写 MIME、非负整数长度和 64 位小写十六进制 SHA-256，针对实际保留的字节而非转换前的数据。
- location 是以下三者之一：`{type:"eupho_raw_data",raw_data_id}`（小写 UUIDv7，作用域限定为同实例同账号）；`{type:"relative_path",path}`（ZIP 内 `assets/` 加 sha256）；`{type:"unavailable",reason}`，reason 取 `source_missing | excluded_by_policy | too_large | unsupported`。策略排除时不得保留文件名、摘要、长度等旁路信息。网络异常不是永久缺失。

只有明确允许保留的实际字节才可以写入可用位置。平台仅留规范化后的图片时使用 `normalized`，不可声称存下了原始文件。策略排除使用不含文件名或内容摘要的本轮局部标识，例如：

```json
{
  "id": "clip",
  "origin": "user",
  "quality": "unknown",
  "location": {"type": "unavailable", "reason": "excluded_by_policy"}
}
```

## 存储环境

[离线 ZIP](archive.md) 只允许包内相对路径或不可用标记；[Eupho 原件](eupho-mapping.md) 只允许同实例同账号的已确认原件或不可用标记。相同位置不能声明互相矛盾的长度和摘要。跨环境转换只在授权范围内解析资产，重写位置，保留内容块的顺序。
