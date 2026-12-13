"""Coverage-guided Atheris fuzz target for SQLite data-quality boundaries."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import atheris

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "data-engineering-toolkit")
)
with atheris.instrument_imports():
    import quality


@atheris.instrument_func
def test_one_input(data):
    data = data[:256]
    if data and data[0] % 5 == 0:
        invalid = "\x00" if data[0] % 2 else ""
        try:
            quality.identifier(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid identifier accepted")
    split = 1 + (data[0] % min(64, len(data))) if data else 0
    name = "fuzz_" + data[1:split].decode("utf-8", errors="replace").replace("\x00", "")
    values = [None if b % 7 == 0 else b % 13 for b in data[split:]]
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute(f"CREATE TABLE {quality.identifier(name)} (value INTEGER)")
        db.executemany(
            f"INSERT INTO {quality.identifier(name)} VALUES (?)", [(v,) for v in values]
        )
        result = quality.check(db, name, not_null=["value"], unique=["value"])
        nonnull = [v for v in values if v is not None]
        assert result[0]["violations"] == values.count(None)
        assert result[1]["violations"] == len(nonnull) - len(set(nonnull))


if __name__ == "__main__":
    atheris.Setup(sys.argv, test_one_input)
    atheris.Fuzz()
