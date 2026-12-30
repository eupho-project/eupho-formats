import io
import json
import stat
import sys
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/ai-conversation/v1"
sys.path[:0] = [str(ROOT / "validators/python"), str(EXAMPLES)]
from acf import SCHEMA, Draft202012Validator, loads
from archive import pack, verify
from synthetic import example, payloads

RAW = (EXAMPLES / "turn.json").read_bytes()


def encode(doc):
    return json.dumps(doc).encode()


def source(key):
    return io.BytesIO(payloads()[key])


class Contract(unittest.TestCase):
    def test_schema_and_example(self):
        Draft202012Validator.check_schema(SCHEMA)
        self.assertEqual(loads(RAW, "eupho"), example())
        with self.assertRaises(ValueError):
            loads(RAW, "zip")

    def test_graph(self):
        for change in (
            "duplicate",
            "cycle",
            "missing",
            "extra",
            "kind",
            "leak",
            "raw",
            "version",
            "time",
            "range",
            "file",
        ):
            doc = example()
            assets, ms = doc["assets"], doc["messages"]
            if change == "duplicate":
                ms.append(ms[0])
            if change == "cycle":
                ms[0]["replaces_id"] = "m2"
            if change == "missing":
                assets.pop()
            if change == "extra":
                assets.append({**assets[0], "id": "extra"})
            if change == "kind":
                assets[0]["media_type"] = "audio/wav"
            if change == "leak":
                assets[-1]["name"] = "private"
            if change == "raw":
                assets[0]["location"]["raw_data_id"] = "not-a-uuid"
            if change == "version":
                doc["schema_version"] = 2
            if change == "time":
                ms[1]["created_at"] = "2026-01-32T00:00:00Z"
            if change == "range":
                ms[1]["created_at"] = "2026-01-02T00:00:04Z"
            if change == "file":
                assets[0]["name"] = "../x"
            with self.subTest(change=change), self.assertRaises(ValueError):
                loads(encode(doc))

    def test_bad_json(self):
        for raw in (
            b"\xff",
            b"\xef\xbb\xbf" + RAW,
            b'{"schema_version":1,' + RAW[1:],
            RAW.replace(b'"demo"', b'"\\ud800"'),
            RAW.replace(b'"demo"', b'"\\u0000"'),
        ):
            with self.assertRaises(ValueError):
                loads(raw)

    def test_interrupted_replacement_and_unavailable(self):
        doc = example()
        doc["turn"].update(status="interrupted", interaction_type="goal")
        doc["messages"][1].update(interrupted=True, replaces_id="old")
        doc["messages"][1]["parts"].append({"type": "data", "data": {"score": 1.0}})
        doc["messages"][0]["parts"].append({"type": "file", "asset_id": "table"})
        self.assertEqual(loads(encode(doc)), doc)
        with self.assertRaises(ValueError):
            loads(encode(doc).replace(b"1.0}", b"NaN}"))

    def test_round_trip_and_dedup(self):
        doc = example()
        doc["assets"].append({**doc["assets"][0], "id": "copy"})
        doc["messages"][1]["parts"].append({"type": "image", "asset_id": "copy"})
        out = io.BytesIO()
        pack(encode(doc), source, out)
        with ZipFile(out) as z:
            self.assertEqual(len(z.namelist()), 4)
        checked = verify(out)
        self.assertEqual(checked["messages"], doc["messages"])
        self.assertEqual(checked["assets"][3], doc["assets"][3])
        with self.assertRaises(ValueError):
            loads(encode(checked), "eupho")
        with self.assertRaises(ValueError):
            pack(RAW, lambda _: io.BytesIO(b"bad"), io.BytesIO())

    def test_hostile_archives(self):
        source_zip = io.BytesIO()
        pack(RAW, source, source_zip)
        for mode in ("extra", "link", "missing", "changed", "compressed", "duplicate"):
            dest = io.BytesIO()
            with ZipFile(source_zip) as original, ZipFile(dest, "w") as z:
                for i, path in enumerate(original.namelist()):
                    entry = ZipInfo(path)
                    data = original.read(path)
                    if i == 1:
                        if mode == "link":
                            entry.external_attr = stat.S_IFLNK << 16
                        if mode == "missing":
                            continue
                        if mode == "changed":
                            data = bytes(len(data))
                        if mode == "compressed":
                            entry.compress_type = ZIP_DEFLATED
                    z.writestr(entry, data)
                if mode == "extra":
                    z.writestr("../x", b"")
                if mode == "duplicate":
                    with self.assertWarns(UserWarning):
                        z.writestr("conversation.json", RAW)
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                verify(dest)
