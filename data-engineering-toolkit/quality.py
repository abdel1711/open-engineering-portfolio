"""Minimal SQLite data-quality proof of concept; standard library only."""

import sqlite3


def identifier(name: str) -> str:
    if not isinstance(name, str) or not name or "\x00" in name:
        raise ValueError("Invalid SQL identifier")
    return '"' + name.replace('"', '""') + '"'


def check(conn: sqlite3.Connection, table: str, *, not_null=(), unique=()):
    """Return real SQL violation counts; unique checks ignore NULL values.

    A duplicate count is the number of excess non-null rows beyond the first
    occurrence of each value. Missing tables/columns are explicit errors.
    """
    t = identifier(table)
    tables = conn.execute(
        "SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name=?",
        (table,),
    ).fetchall()
    if not tables:
        raise ValueError("Unknown table: " + table)
    cols = {row[1] for row in conn.execute(f"PRAGMA table_info({t})")}
    result = []
    for kind, requested in (("not_null", not_null), ("unique", unique)):
        for name in requested:
            if name not in cols:
                raise ValueError("Unknown column: " + str(name))
            c = identifier(name)
            if kind == "not_null":
                sql = f"SELECT COUNT(*) FROM {t} WHERE {c} IS NULL"
            else:
                sql = f"SELECT COALESCE(SUM(n-1),0) FROM (SELECT COUNT(*) AS n FROM {t} WHERE {c} IS NOT NULL GROUP BY {c})"
            count = conn.execute(sql).fetchone()[0]
            result.append(
                {
                    "check": kind,
                    "column": name,
                    "violations": count,
                    "passed": count == 0,
                }
            )
    return result
