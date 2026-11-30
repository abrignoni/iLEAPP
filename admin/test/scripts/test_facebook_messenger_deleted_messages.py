"""Tests for facebook_messenger_deleted_messages.

They prove the module's own rules on synthetic values: one row per record of
local_message_persistence_store_deleted_messages in a reverb_db_<id>.db file, a record
held in two copies of one account reported once, records of different accounts kept
apart, and a negative time left blank. They say nothing about what the app
stores; that is measured in the artifact's notes.

Run from an iLEAPP checkout:
    python -m unittest discover -s admin/test/scripts -p "test_facebook_messenger*.py"
"""

import fnmatch
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.artifacts import facebookMessenger as fm  # noqa: E402

FULL = """CREATE TABLE local_message_persistence_store_deleted_messages(pk INTEGER PRIMARY KEY,
    deleted_message_payload BLOB, thread_id TEXT, offline_threading_id TEXT,
    deletion_offline_threading_id TEXT, deletion_timestamp_ms INTEGER,
    is_local_only_message INTEGER, message_timestamp_ms INTEGER, deletion_message_payload BLOB,
    toplevel_offline_threading_id TEXT, supplemental_key TEXT);"""
# The shape on iphone11_ios17 and otto_ios17: no supplemental_key.
NO_SUPPLEMENTAL = """CREATE TABLE local_message_persistence_store_deleted_messages(
    pk INTEGER PRIMARY KEY, deleted_message_payload BLOB, thread_id TEXT,
    offline_threading_id TEXT, deletion_offline_threading_id TEXT,
    deletion_timestamp_ms INTEGER, is_local_only_message INTEGER, message_timestamp_ms INTEGER,
    deletion_message_payload BLOB, toplevel_offline_threading_id TEXT);"""

MESSENGER = "AppGroup/M/Library/Application Support/lightspeed-userDatabases"
FACEBOOK = "AppGroup/F/cask/+42/FBMessagingMailboxCaskStore/2"


def store(root, folder, rows, schema=FULL, name="reverb_db_42.db"):
    path = Path(root) / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(schema)
    width = len(db.execute(
        "PRAGMA table_info(local_message_persistence_store_deleted_messages)").fetchall())
    db.executemany("INSERT INTO local_message_persistence_store_deleted_messages "
                   f"VALUES({','.join('?' * width)})", [row[:width] for row in rows])
    db.commit()
    db.close()
    return path


def run(root, files):
    context = SimpleNamespace(
        get_files_found=lambda: [str(f) for f in files],
        get_relative_path=lambda p: str(Path(p).relative_to(root)).replace(chr(92), "/"))
    headers, rows, source = fm.facebook_messenger_deleted_messages.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return {h: i for i, h in enumerate(names)}, rows, source


ROW = (1, None, "43", "o1", "d1", 1700000005123, 0, 1700000000456, None, None, None)


class DeletedMessages(unittest.TestCase):
    def test_values_times_and_payload_sizes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, [
                (1, b"abc", "43", "o1", "d1", 1700000005000, 0, 1700000000000, b"de", "t1", "k1"),
                (2, None, "43", "o2", None, 1700000006000, 1, -1, None, None, None)])
            col, rows, source = run(directory, [path])
            self.assertEqual(len(rows), 2)
            first, second = rows
            self.assertEqual(first[col["Deletion Timestamp"]].timestamp(), 1700000005)
            self.assertEqual(first[col["Message Timestamp"]].timestamp(), 1700000000)
            self.assertEqual([first[col[h]] for h in (
                "Account ID", "Thread ID", "Offline Threading ID", "Deletion Offline Threading ID",
                "Top-level Offline Threading ID", "Supplemental Key", "Local Only (as stored)",
                "Deleted Message Payload Size", "Deletion Message Payload Size")],
                ["42", "43", "o1", "d1", "t1", "k1", 0, 3, 2])
            self.assertEqual(second[col["Message Timestamp"]], "")
            self.assertEqual(second[col["Deleted Message Payload Size"]], "")
            self.assertEqual(second[col["Local Only (as stored)"]], 1)
            self.assertEqual(source, f"{MESSENGER}/reverb_db_42.db")

    def test_a_record_held_only_in_the_wal_is_read_through_the_declared_paths(self):
        paths = fm.__artifacts_v2__["facebook_messenger_deleted_messages"]["paths"]
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory) / "work"
            work.mkdir()
            live = sqlite3.connect(work / "reverb_db_42.db")
            live.execute("PRAGMA journal_mode=WAL")
            live.execute("PRAGMA wal_autocheckpoint=0")
            live.executescript(FULL)
            live.commit()
            # the table goes into the main file; the row below stays in the -wal
            live.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            live.execute("INSERT INTO local_message_persistence_store_deleted_messages "
                         "VALUES(1,NULL,'43','o1','d1',1700000005000,0,1700000000000,NULL,NULL,NULL)")
            live.commit()
            for folder in (MESSENGER, FACEBOOK):
                # copy while the writer is open, so the row stays in the -wal only
                staged = []
                for name in ("reverb_db_42.db", "reverb_db_42.db-wal"):
                    target = Path(directory) / "extraction" / folder / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(work / name, target)
                    staged.append(target)
                main_only = sqlite3.connect(f"file:{staged[0]}?immutable=1", uri=True)
                self.assertEqual(main_only.execute(
                    "SELECT count(*) FROM local_message_persistence_store_deleted_messages"
                ).fetchone()[0], 0)
                main_only.close()
                for target in staged:
                    self.assertTrue(any(fnmatch.fnmatch("/" + str(target.relative_to(directory)), pattern)
                                        for pattern in paths), target.name)
                _col, rows, _source = run(Path(directory) / "extraction", staged)
                self.assertEqual(len(rows), 1, folder)
            live.close()

    def test_table_without_supplemental_key(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, [ROW], schema=NO_SUPPLEMENTAL)
            col, rows, _source = run(directory, [path])
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][col["Supplemental Key"]], "")

    def test_two_copies_of_one_account_merge(self):
        with tempfile.TemporaryDirectory() as directory:
            messenger = store(directory, MESSENGER, [ROW])
            # a second copy that keeps both times only to the second (synthetic; not seen
            # in this table on the corpus)
            whole = ROW[:5] + (1700000005000,) + ROW[6:7] + (1700000000000,) + ROW[8:]
            facebook = store(directory, FACEBOOK, [whole])
            col, rows, _source = run(directory, [facebook, messenger])
            self.assertEqual(len(rows), 1)
            self.assertIn("; ", rows[0][-1])
            # the module's converter shows whole seconds
            self.assertEqual(rows[0][col["Deletion Timestamp"]].timestamp(), 1700000005)
            self.assertEqual(rows[0][col["Message Timestamp"]].timestamp(), 1700000000)

    def test_two_identical_rows_of_one_file_are_both_kept(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, [ROW, (2,) + ROW[1:]])
            _col, rows, _source = run(directory, [path])
            self.assertEqual(len(rows), 2)

    def test_two_accounts_stay_apart(self):
        with tempfile.TemporaryDirectory() as directory:
            first = store(directory, MESSENGER, [ROW], name="reverb_db_42.db")
            second = store(directory, MESSENGER, [ROW], name="reverb_db_77.db")
            col, rows, _source = run(directory, [first, second])
            self.assertEqual(sorted(r[col["Account ID"]] for r in rows), ["42", "77"])
            self.assertFalse(any("; " in r[-1] for r in rows))

    def test_other_files_and_a_missing_table_give_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            empty = Path(directory) / MESSENGER / "reverb_db_42.db"
            empty.parent.mkdir(parents=True)
            sqlite3.connect(empty).execute("CREATE TABLE other(x)").connection.close()
            decoy = store(directory, MESSENGER, [ROW], name="42.db")
            _col, rows, source = run(directory, [empty, decoy])
            self.assertEqual(rows, [])
            self.assertEqual(source, "")

    def test_a_failed_read_is_logged(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, [], schema="""CREATE TABLE
                local_message_persistence_store_deleted_messages(pk, thread_id);""")
            with mock.patch("scripts.ilapfuncs.logfunc") as log:
                _col, rows, _source = run(directory, [path])
            self.assertEqual(rows, [])
            self.assertTrue(any("Error with" in str(c) for c in log.call_args_list))


if __name__ == "__main__":
    unittest.main()
