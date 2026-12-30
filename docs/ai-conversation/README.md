# AI Conversation Format v1

ACF 保存实际发生的一轮用户可见交互。消息是一组有序的文字、结构化数据或附件引用，能够表达中断、分叉和重新生成。它不是模型调用报文，也不是聊天应用。

## 先看一条最小消息

```json
{
  "schema_version": 1,
  "platform": "demo",
  "conversation": {"id": "c1"},
  "turn": {
    "id": "t1", "interaction_type": "interactive", "status": "interrupted",
    "started_at": "2026-01-01T00:00:00Z", "ended_at": "2026-01-01T00:00:01Z"
  },
  "messages": [{
    "id": "m1", "role": "user", "created_at": "2026-01-01T00:00:00Z",
    "parts": [{"type": "text", "text": "画一个圆。"}]
  }],
  "assets": []
}
```

在助手回答前打断的交互只保留用户消息。完整的[合成示例](../../examples/ai-conversation/v1/turn.json)跨过午夜，含 CSV、音频、助手图片和一项因策略未保存的视频。可以对照[消息规范](specification.md)、[附件语义](attachments.md)与 [JSON Schema](../../schemas/ai-conversation/v1/turn.schema.json)阅读。

## 本地验证

Python 3.11+。从本目录执行（首次使用 uv 可获取 jsonschema，测试不访问服务）：

```sh
uv run --no-project --with jsonschema==4.25.1 python -B -m unittest discover -s tests -v
uv run --no-project --with jsonschema==4.25.1 python -B - <<'PY'
from io import BytesIO
from pathlib import Path
import sys
sys.path[:0] = ["validators/python", "examples/ai-conversation/v1"]
from synthetic import payloads
from acf import loads
from archive import pack, verify
raw = Path('examples/ai-conversation/v1/turn.json').read_bytes()
assert loads(raw, profile='eupho')['turn']['status'] == 'completed'
assets = payloads()  # 合成输入的显式授权映射，不从正文推导路径
buf = BytesIO()
pack(raw, lambda key: BytesIO(assets[key]), buf)
print(verify(buf)['conversation']['title'])
PY
```

示例只使用[本地合成字节](../../examples/ai-conversation/v1/synthetic.py)，不会读取真实聊天或连接 Eupho。[严格读取器](../../validators/python/acf.py)验证一轮的字段和引用，[ZIP 工具](../../validators/python/archive.py)另外核对归档字节。多轮关系需要在已获授权的归档范围内复核。

## 选择交换方式

要离线传递完整对话，使用 [ZIP 归档](archive.md)；要接入 Eupho，按 [Eupho 映射](eupho-mapping.md)分别上传附件与 JSON。两者使用同一消息模型，不将 ZIP 当作 JSON 原件上传。
