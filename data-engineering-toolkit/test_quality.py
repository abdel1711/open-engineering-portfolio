import sqlite3
import unittest

from quality import check


class QualityTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE sample (id INTEGER, label TEXT)")

    def test_clean(self):
        self.db.executemany("INSERT INTO sample VALUES (?,?)", [(1, "a"), (2, "b")])
        self.assertTrue(
            all(
                x["passed"]
                for x in check(self.db, "sample", not_null=["id"], unique=["id"])
            )
        )

    def test_null(self):
        self.db.execute("INSERT INTO sample VALUES (NULL,'a')")
        self.assertEqual(check(self.db, "sample", not_null=["id"])[0]["violations"], 1)

    def test_duplicates(self):
        self.db.executemany(
            "INSERT INTO sample VALUES (?,?)", [(1, "a"), (1, "b"), (1, "c"), (2, "d")]
        )
        self.assertEqual(check(self.db, "sample", unique=["id"])[0]["violations"], 2)

    def test_null_excluded_from_unique(self):
        self.db.executemany(
            "INSERT INTO sample VALUES (?,?)", [(None, "a"), (None, "b")]
        )
        self.assertTrue(check(self.db, "sample", unique=["id"])[0]["passed"])

    def test_unknown_column(self):
        with self.assertRaises(ValueError):
            check(self.db, "sample", not_null=["missing"])

    def test_unknown_table(self):
        with self.assertRaises(ValueError):
            check(self.db, "missing", not_null=["id"])

    def test_quoted_identifier(self):
        self.db.execute('CREATE TABLE "order details" ("select" TEXT)')
        self.db.execute('INSERT INTO "order details" VALUES (NULL)')
        self.assertEqual(
            check(self.db, "order details", not_null=["select"])[0]["violations"], 1
        )

    def test_adversarial_identifier_is_data(self):
        name = 'x"; DROP TABLE sample; --'
        self.db.execute('CREATE TABLE "x""; DROP TABLE sample; --" (id INTEGER)')
        self.db.execute('INSERT INTO "x""; DROP TABLE sample; --" VALUES (NULL)')
        result = check(self.db, name, not_null=["id"])
        self.assertEqual(result[0]["violations"], 1)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM sample").fetchone()[0], 0
        )

    def test_unknown_identifier_cannot_execute_sql(self):
        with self.assertRaises(ValueError):
            check(self.db, "sample", not_null=['id"; DROP TABLE sample; --'])
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) FROM sample").fetchone()[0], 0
        )

    def test_empty(self):
        self.assertTrue(
            check(self.db, "sample", not_null=["id"], unique=["id"])[0]["passed"]
        )


if __name__ == "__main__":
    unittest.main()


class IdentifierBoundaryTests(unittest.TestCase):
    def test_invalid_identifier(self):
        from quality import identifier

        for value in ("", "bad\x00name", None):
            with self.assertRaises(ValueError):
                identifier(value)
