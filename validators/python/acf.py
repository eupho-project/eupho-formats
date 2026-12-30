"""Strict, offline reader for an AI Conversation Format v1 turn (Python 3.11+)."""

import json
import math
from datetime import datetime
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from jsonschema import Draft202012Validator

# Consumers may vendor the exact reader and schema together for offline use.
_HERE = Path(__file__).resolve()
_SCHEMA_FILE = _HERE.with_name("turn.schema.json")
if not _SCHEMA_FILE.is_file() and _HERE.parent.parts[-2:] == ("validators", "python"):
    _SCHEMA_FILE = _HERE.parents[2] / "schemas/ai-conversation/v1/turn.schema.json"
SCHEMA = json.loads(_SCHEMA_FILE.read_bytes())
_VALIDATOR = Draft202012Validator(SCHEMA)


def _object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key")
    return result


def _scalar_check(value):
    if isinstance(value, str):
        value.encode("utf-8", "strict")
        if "\0" in value:
            raise ValueError("NUL character")
    elif isinstance(value, float) and not math.isfinite(value):
        raise ValueError("non-finite number")
    elif isinstance(value, dict):
        for key, item in value.items():
            _scalar_check(key)
            _scalar_check(item)
    elif isinstance(value, list):
        for item in value:
            _scalar_check(item)


def _time(value):
    if not value.endswith("Z"):
        raise ValueError("expected UTC timestamp")
    return datetime.fromisoformat(value)


def _validate(doc, profile):
    _scalar_check(doc)
    if not _VALIDATOR.is_valid(doc) or type(doc["schema_version"]) is not int:
        raise ValueError("invalid v1 document structure")
    turn = doc["turn"]
    start, end = _time(turn["started_at"]), _time(turn["ended_at"])
    if start > end or doc["platform"].endswith("\n"):
        raise ValueError("invalid envelope")
    conversation = doc["conversation"]
    if conversation["id"] == conversation.get("forked_from"):
        raise ValueError("self fork")
    assets = {}
    locations = {}
    for asset in doc["assets"]:
        if asset["id"] in assets:
            raise ValueError("duplicate asset")
        assets[asset["id"]] = asset
        loc = asset["location"]
        if type(asset.get("size_bytes", 0)) is not int or asset.get(
            "media_type", ""
        ).endswith("\n"):
            raise ValueError("invalid byte metadata")
        if loc["type"] == "unavailable":
            if loc["reason"] == "excluded_by_policy" and asset.keys() - {
                "location",
                "id",
                "origin",
                "quality",
            }:
                raise ValueError("excluded asset exposes metadata")
            continue
        if loc["type"] == "relative_path":
            if profile == "eupho" or loc["path"] != "assets/" + asset["sha256"]:
                raise ValueError("unexpected local path")
            key = loc["path"]
        else:
            if profile == "zip":
                raise ValueError("external reference in archive")
            key = loc["raw_data_id"]
        identity = (asset["size_bytes"], asset["sha256"])
        if locations.setdefault(key, identity) != identity:
            raise ValueError("inconsistent byte metadata")
    used, edges = set(), {}
    for message in doc["messages"]:
        if not start <= _time(message["created_at"]) <= end:
            raise ValueError("message outside turn")
        if message["id"] in edges:
            raise ValueError("duplicate message")
        edges[message["id"]] = [
            message[k] for k in ("parent_id", "replaces_id") if k in message
        ]
        for part in message["parts"]:
            if "asset_id" not in part:
                continue
            ref = part["asset_id"]
            if ref not in assets:
                raise ValueError("missing asset")
            used.add(ref)
            mime = assets[ref].get("media_type")
            if (
                mime
                and part["type"] != "file"
                and not mime.startswith(part["type"] + "/")
            ):
                raise ValueError("media kind mismatch")
    if used != assets.keys():
        raise ValueError("unreferenced asset")
    try:
        TopologicalSorter(edges).prepare()
    except CycleError:
        raise ValueError("cyclic message graph") from None


def loads(raw: bytes, profile: str = "generic") -> dict:
    """Validate one immutable byte string. Never follow references or log the payload."""
    if profile not in ("generic", "zip", "eupho"):
        raise ValueError("unknown profile")
    try:
        doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_object)
        _validate(doc, profile)
        return doc
    except (RecursionError, OverflowError, UnicodeError, json.JSONDecodeError):
        raise ValueError("invalid JSON encoding, nesting or range") from None
