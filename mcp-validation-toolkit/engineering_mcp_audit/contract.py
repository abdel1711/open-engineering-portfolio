"""Strict structural comparison of MCP tool contracts, not semantic compatibility."""

import hashlib
import json


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("ascii")


def snapshot(tools):
    """Build a snapshot from actual SDK tool descriptions, rejecting duplicates."""
    result = {}
    for tool in tools:
        if tool.name in result:
            raise ValueError("Duplicate tool name")
        result[tool.name] = {
            "input_schema": tool.input_schema,
            "output_schema": tool.output_schema,
        }
    return {"schema_version": 1, "tools": result}


def validate_snapshot(data):
    if not isinstance(data, dict) or set(data) != {"schema_version", "tools"}:
        raise ValueError("Invalid snapshot envelope")
    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        raise ValueError("Unsupported snapshot version")
    tools = data["tools"]
    if not isinstance(tools, dict):
        raise ValueError("Invalid tool map")
    for name, schemas in tools.items():
        if not isinstance(name, str) or not name or not isinstance(schemas, dict):
            raise ValueError("Invalid tool entry")
        if set(schemas) != {"input_schema", "output_schema"}:
            raise ValueError("Invalid schema entry")
        if not isinstance(schemas["input_schema"], dict):
            raise ValueError("Invalid input schema")
        if schemas["output_schema"] is not None and not isinstance(
            schemas["output_schema"], dict
        ):
            raise ValueError("Invalid output schema")
    canonical(data)


def fingerprint(data):
    validate_snapshot(data)
    return hashlib.sha256(canonical(data)).hexdigest()


def compare(before, after):
    """Report any structural change; additions also fail strict equality."""
    validate_snapshot(before)
    validate_snapshot(after)
    old, new = before["tools"], after["tools"]
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = [
        {
            "name": name,
            "fields": [
                field
                for field in ("input_schema", "output_schema")
                if canonical(old[name][field]) != canonical(new[name][field])
            ],
        }
        for name in sorted(old.keys() & new.keys())
        if canonical(old[name]) != canonical(new[name])
    ]
    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "before_sha256": fingerprint(before),
        "after_sha256": fingerprint(after),
        "passed": not (added or removed or changed),
    }


def read_baseline(path):
    def no_duplicates(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result

    # Limit file reads before parsing. The envelope may be a previous CLI report.
    with path.open("rb") as stream:
        raw = stream.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Baseline exceeds size limit")
    data = json.loads(raw, object_pairs_hook=no_duplicates)
    if isinstance(data, dict) and "contract" in data:
        data = data["contract"]
    validate_snapshot(data)
    return data
