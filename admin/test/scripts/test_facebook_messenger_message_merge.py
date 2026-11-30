"""Tests for how facebookMessengerCalls, facebookMessengerChats and
facebookMessengerSecretConversations merge rows across the two mailbox copies.

They prove the module's own rules on synthetic values: a row held in the Messenger and the
Facebook copy of one account is reported once, two equal rows of one file stay two rows,
rows with different message ids stay apart, and different accounts never merge. They say
nothing about what the app stores; that is measured in the artifacts' notes.

Run from an iLEAPP checkout:
    python -m unittest discover -s admin/test/scripts -p "test_facebook_messenger*.py"
"""

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.artifacts import facebookMessenger as fm  # noqa: E402

MESSENGER = "AppGroup/M/Library/Application Support/lightspeed-userDatabases"
FACEBOOK = "AppGroup/F/cask/+42/FBMessagingMailboxCaskStore/2"

SCHEMA = """
CREATE TABLE messages(message_id TEXT, thread_key INTEGER, sender_id INTEGER,
    timestamp_ms INTEGER, text TEXT, has_attachment INTEGER);
CREATE VIEW thread_messages AS SELECT * FROM messages;
CREATE TABLE contacts(id INTEGER, name TEXT);
CREATE TABLE attachments(message_id TEXT, filename TEXT, filesize INTEGER,
    title_text TEXT, subtitle_text TEXT);
CREATE TABLE attachment_items(message_id TEXT, title_text TEXT, subtitle_text TEXT);
CREATE TABLE _user_info(facebook_user_id INTEGER);
CREATE TABLE secure_messages(message_id TEXT, thread_key INTEGER, sender_id INTEGER,
    timestamp_ms INTEGER, text TEXT, secure_message_attachments_encrypted BLOB);
"""


def store(root, folder, name, messages=(), attachments=(), secure=()):
    path = Path(root) / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO contacts VALUES(?,?)", [(42, "Owner"), (7, "Friend")])
    db.execute("INSERT INTO _user_info VALUES(42)")
    db.executemany("INSERT INTO messages VALUES(?,?,?,?,?,?)", messages)
    db.executemany("INSERT INTO attachments VALUES(?,?,?,?,?)", attachments)
    db.executemany("INSERT INTO secure_messages VALUES(?,?,?,?,?,?)", secure)
    db.commit()
    db.close()
    return path


def run(function, root, files):
    context = SimpleNamespace(
        get_files_found=lambda: [str(f) for f in files],
        get_relative_path=lambda p: str(Path(p).relative_to(root)).replace(chr(92), "/"))
    headers, rows, source = getattr(fm, function).__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return {h: i for i, h in enumerate(names)}, rows, source


OK_1 = ("m1", 9, 7, 1700000000100, "ok", None)
OK_2 = ("m2", 9, 7, 1700000000100, "ok", None)
SENT = ("m3", 9, 42, 1700000001000, "hello", None)
CALL = ("c1", 9, 7, 1700000002000, None, 1)
CALL_ATTACHMENT = ("c1", None, None, "Audio call", "2 min")


class MessageMerge(unittest.TestCase):
    def test_two_equal_messages_of_one_file_are_both_kept(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, "42.db", messages=[OK_1, OK_2])
            col, rows, _source = run("facebookMessengerChats", directory, [path])
            self.assertEqual([r[col["Message"]] for r in rows], ["ok", "ok"])

    def test_one_message_in_both_copies_is_reported_once(self):
        with tempfile.TemporaryDirectory() as directory:
            messenger = store(directory, MESSENGER, "42.db", messages=[OK_1, SENT])
            facebook = store(directory, FACEBOOK, "fb-msys-42.db", messages=[OK_1, SENT])
            col, rows, _source = run("facebookMessengerChats", directory, [messenger, facebook])
            self.assertEqual(len(rows), 2)
            self.assertTrue(all("; " in r[col["Source File"]] for r in rows))

    def test_equal_values_with_different_message_ids_stay_apart_across_copies(self):
        with tempfile.TemporaryDirectory() as directory:
            messenger = store(directory, MESSENGER, "42.db", messages=[OK_1])
            facebook = store(directory, FACEBOOK, "fb-msys-42.db", messages=[OK_2])
            _col, rows, _source = run("facebookMessengerChats", directory, [messenger, facebook])
            self.assertEqual(len(rows), 2)
            self.assertFalse(any("; " in r[-1] for r in rows))

    def test_two_accounts_stay_apart(self):
        with tempfile.TemporaryDirectory() as directory:
            first = store(directory, MESSENGER, "42.db", messages=[OK_1])
            second = store(directory, MESSENGER, "77.db", messages=[OK_1])
            _col, rows, _source = run("facebookMessengerChats", directory, [first, second])
            self.assertEqual(len(rows), 2)

    def test_chat_columns_and_direction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, "42.db", messages=[SENT, OK_1])
            col, rows, source = run("facebookMessengerChats", directory, [path])
            received, sent = rows  # ordered by time
            self.assertEqual(len(sent), len(col))
            self.assertEqual(sent[col["Timestamp"]].timestamp(), 1700000001)
            self.assertEqual([sent[col[h]] for h in (
                "Message Direction", "Sender Name", "Message", "Sender ID", "Thread ID")],
                ["Sent", "Owner (Local User)", "hello", 42, 9])
            self.assertEqual([received[col[h]] for h in (
                "Message Direction", "Sender Name", "Sender ID")], ["Received", "Friend", 7])
            self.assertEqual(sent[col["Source File"]], f"{MESSENGER}/42.db")
            self.assertEqual(source, f"{MESSENGER}/42.db")

    def test_a_time_not_above_zero_is_reported_as_stored(self):
        with tempfile.TemporaryDirectory() as directory:
            path = store(directory, MESSENGER, "42.db", messages=[("m9", 9, 7, 0, "x", None)])
            col, rows, _source = run("facebookMessengerChats", directory, [path])
            self.assertEqual(rows[0][col["Timestamp"]], 0)

    def test_calls_merge_by_message(self):
        with tempfile.TemporaryDirectory() as directory:
            call_2 = ("c2",) + CALL[1:]
            messenger = store(directory, MESSENGER, "42.db", messages=[CALL, call_2],
                              attachments=[CALL_ATTACHMENT, ("c2",) + CALL_ATTACHMENT[1:]])
            facebook = store(directory, FACEBOOK, "fb-msys-42.db", messages=[CALL],
                             attachments=[CALL_ATTACHMENT])
            col, rows, _source = run("facebookMessengerCalls", directory, [messenger, facebook])
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(rows[0]), len(col))
            self.assertEqual([r[col["Call Type"]] for r in rows], ["Audio call", "Audio call"])
            self.assertEqual(sorted("; " in r[-1] for r in rows), [False, True])

    def test_secret_conversations_merge_by_message(self):
        with tempfile.TemporaryDirectory() as directory:
            secret = [("s1", 9, 7, 1700000003000, "t", b"x"), ("s2", 9, 7, 1700000003000, "t", b"x")]
            messenger = store(directory, MESSENGER, "42.db", secure=secret)
            facebook = store(directory, FACEBOOK, "fb-msys-42.db", secure=secret[:1])
            col, rows, _source = run("facebookMessengerSecretConversations", directory,
                                     [messenger, facebook])
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(rows[0]), len(col))
            self.assertEqual(sorted("; " in r[-1] for r in rows), [False, True])


if __name__ == "__main__":
    unittest.main()
