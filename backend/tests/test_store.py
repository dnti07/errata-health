"""Storage guarantees for the local single-subject exercise."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from backend.app.database import check_chain, initialise, record, transaction


class Ledger(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "sandbox.db"
        initialise(self.path)

    def test_repeatable_boot(self):
        initialise(self.path)
        with transaction(self.path) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM notes").fetchone()[0], 4)
            self.assertEqual(db.execute("SELECT count(*) FROM migrations").fetchone()[0], 1)
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
            self.assertTrue(check_chain(db))
            db.execute("UPDATE migrations SET digest='invalid'")
        with self.assertRaisesRegex(RuntimeError, "Migration changed"):
            initialise(self.path)

    def test_snapshot_and_ledger_frozen(self):
        with transaction(self.path) as db:
            for sql in [
                "DELETE FROM notes WHERE id='C03'",
                "UPDATE notes SET version=7 WHERE id='C03'",
                "UPDATE revisions SET payload='{}'",
                "DELETE FROM revisions",
                "DELETE FROM audit",
                "UPDATE audit SET target='X'",
            ]:
                with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError):
                    db.execute(sql)
            self.assertTrue(check_chain(db))

    def test_detects_modified_event_and_rolls_back(self):
        with self.assertRaisesRegex(ValueError, "abort"), transaction(self.path) as db:
            record(db, "operator", "temporary", "example")
            db.execute("DROP TRIGGER no_audit_update")
            db.execute("UPDATE audit SET actor='changed'")
            self.assertFalse(check_chain(db))
            raise ValueError("abort")
        with transaction(self.path) as db:
            self.assertTrue(check_chain(db))
            self.assertEqual(db.execute("SELECT count(*) FROM audit").fetchone()[0], 1)
