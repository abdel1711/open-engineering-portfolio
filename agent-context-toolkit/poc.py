"""Portable records with deterministic identities and explicit access checks."""

import hashlib
import json


def record(kind, text, source, scope="public"):
    if not all(isinstance(v, str) and v.strip() for v in (kind, text, source, scope)):
        raise ValueError("Nonempty string fields required")
    payload = {"kind": kind, "text": text, "source": source, "scope": scope}
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
    return dict(payload, id=hashlib.sha256(raw).hexdigest())


def validate(r):
    expected = record(r["kind"], r["text"], r["source"], r["scope"])
    if r != expected:
        raise ValueError("Invalid record or fingerprint")


def select(records, query, max_chars, allowed_scopes=("public",)):
    if max_chars < 0:
        raise ValueError("Negative budget")
    terms = set(query.lower().split())
    items = {}
    for r in records:
        validate(r)
        if r["scope"] in allowed_scopes:
            items[r["id"]] = r
    ranked = sorted(
        items.values(),
        key=lambda r: (-len(terms & set(r["text"].lower().split())), r["id"]),
    )
    selected = []
    used = 0
    for r in ranked:
        if not (terms & set(r["text"].lower().split())):
            continue
        size = len(r["text"])
        if used + size <= max_chars:
            selected.append(r)
            used += size
    return {"schema_version": 1, "records": selected, "text_characters": used}


if __name__ == "__main__":
    print(
        json.dumps(
            select(
                [
                    record("decision", "use sqlite database", "ADR-01"),
                    record("task", "database migration", "TASK-02"),
                ],
                "database",
                40,
            ),
            indent=2,
        )
    )
