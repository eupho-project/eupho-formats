"""Offline ACF ZIP codec. No network, filesystem extraction or automatic URI resolution."""

import hashlib
import json
import stat
from zipfile import ZIP_STORED, BadZipFile, ZipFile, ZipInfo

from acf import loads

MANIFEST = "conversation.json"
MAX_JSON = 4 * 1024 * 1024
MAX_TOTAL = 1024**3
MAX_ENTRIES = 4096


def _check_assets(doc):
    sizes = {
        a["location"]["path"]: a["size_bytes"]
        for a in doc["assets"]
        if a["location"]["type"] == "relative_path"
    }
    if len(sizes) + 1 > MAX_ENTRIES or sum(sizes.values()) > MAX_TOTAL:
        raise ValueError("archive exceeds local budget")
    return sizes


def _copy(source, size, digest, target=None):
    count, sha = 0, hashlib.sha256()
    while block := source.read(1024**2):
        count += len(block)
        if count > size:
            raise ValueError("oversize payload")
        sha.update(block)
        if target is not None:
            target.write(block)
    if count != size or sha.hexdigest() != digest:
        raise ValueError("payload mismatch")


def pack(raw, open_by_id, output):
    """Write to a new file or private scratch stream. Caller discards output on failure.

    open_by_id(asset_id) returns a context-managed binary stream from an explicit
    authorization map, never an implicitly trusted path from a message.
    """
    if len(raw) > MAX_JSON:
        raise ValueError("manifest too large")
    doc = loads(raw)
    by_path = {}
    for asset in doc["assets"]:
        if asset["location"]["type"] != "unavailable":
            path = "assets/" + asset["sha256"]
            by_path.setdefault(path, asset["id"])
            asset["location"] = {"type": "relative_path", "path": path}
    manifest = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    if len(manifest) > MAX_JSON:
        raise ValueError("manifest too large")
    sizes = _check_assets(loads(manifest, "zip"))
    with ZipFile(
        output, "w" if hasattr(output, "write") else "x", compression=ZIP_STORED
    ) as z:
        z.writestr(ZipInfo(MANIFEST), manifest)
        for path in sorted(sizes):
            with (
                open_by_id(by_path[path]) as source,
                z.open(ZipInfo(path), "w") as target,
            ):
                _copy(source, sizes[path], path[7:], target)


def verify(source):
    """Check the whole package without extracting; returns only the validated manifest."""
    try:
        with ZipFile(source) as z:
            items = z.infolist()
            if not 1 <= len(items) <= MAX_ENTRIES or items[0].filename != MANIFEST:
                raise ValueError("expected manifest first")
            seen = set()
            for info in items:
                kind = stat.S_IFMT(info.external_attr >> 16)
                if (
                    kind not in (0, stat.S_IFREG)
                    or info.flag_bits & 1
                    or info.compress_type != ZIP_STORED
                    or info.file_size != info.compress_size
                    or info.filename != info.orig_filename
                    or info.filename in seen
                ):
                    raise ValueError("invalid or duplicate member")
                seen.add(info.filename)
            if items[0].file_size > MAX_JSON:
                raise ValueError("manifest too large")
            doc = loads(z.read(items[0]), "zip")
            sizes = _check_assets(doc)
            if sizes.keys() != seen - {MANIFEST}:
                raise ValueError("missing or surplus member")
            for entry in items[1:]:
                if entry.file_size != sizes[entry.filename]:
                    raise ValueError("unexpected length")
                with z.open(entry) as f:
                    _copy(f, entry.file_size, entry.filename[7:])
            return doc
    except (BadZipFile, NotImplementedError, RuntimeError) as exc:
        raise ValueError("invalid or unsupported ZIP") from exc
