"""Synthetic dataset: demonstrate real quality findings."""

import json
import sqlite3

from quality import check

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders (id INTEGER, customer TEXT)")
    db.executemany(
        "INSERT INTO orders VALUES (?,?)", [(1, "Alice"), (2, None), (2, "Bob")]
    )
    print(
        json.dumps(check(db, "orders", not_null=["customer"], unique=["id"]), indent=2)
    )
