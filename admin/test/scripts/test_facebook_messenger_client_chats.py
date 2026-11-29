"""Tests for the helpers behind facebook_messenger_client_chats.

They prove the module's own rules on synthetic values: a row merges only with a row
from another copy of the same account, media is found by container and recorded path,
and the store key whose token is the attachment's own is preferred. They say nothing
about what the app stores; that is measured in the artifact's notes.

Run from an iLEAPP checkout:
    python -m unittest discover -s admin/test/scripts -p "test_facebook_messenger*.py"
"""
# pylint: disable=protected-access  # the tests call the module's helpers directly

import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.artifacts import facebookMessenger as fm  # noqa: E402

LIGHT = "/case/AppGroup/AAA/Library/Application Support/lightspeed-userDatabases/123.db"
CASK = "/case/AppGroup/BBB/cask/+123/FBMessagingMailboxCaskStore/2/fb-msys-123.db"
OTHER = "/case/AppGroup/CCC/Library/Application Support/lightspeed-userDatabases/456.db"
ACCOUNTS = {LIGHT: "123", CASK: "123", OTHER: "456"}


def row(text, image="", persisted="", source=LIGHT, mime=""):
    return ("t", "", "Sent", "me", text, image, "1, 2", "1", "", "", mime, "", persisted, source)


VOLATILE = ((1,), (5, 12), (10,))


class MergeAcrossCopies(unittest.TestCase):
    def merge(self, rows):
        return fm._merge_across_copies(rows, ACCOUNTS, volatile=VOLATILE)

    def test_rows_from_both_copies_of_one_account_merge(self):
        merged = self.merge([row("hi"), row("hi", source=CASK)])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0][-1], f"{LIGHT}; {CASK}")

    def test_two_identical_rows_from_one_file_are_both_kept(self):
        merged = self.merge([row("hi"), row("hi")])
        self.assertEqual(len(merged), 2)

    def test_merge_is_one_to_one_across_files(self):
        merged = self.merge([row("hi"), row("hi"), row("hi", source=CASK)])
        self.assertEqual([m[-1] for m in merged], [f"{LIGHT}; {CASK}", LIGHT])

    def test_another_account_never_merges(self):
        merged = self.merge([row("hi"), row("hi", source=OTHER)])
        self.assertEqual(len(merged), 2)

    def test_media_and_path_come_from_one_copy(self):
        merged = self.merge([row("hi", source=CASK), row("hi", "media-1", "media_bank/a.jpg")])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0][5], "media-1")
        self.assertEqual(merged[0][12], "media_bank/a.jpg")

    def test_a_blank_mime_type_does_not_split_a_record(self):
        merged = self.merge([row("hi", mime="image/webp"), row("hi", source=CASK)])
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0][10], "image/webp")

    def test_two_different_mime_types_keep_rows_apart(self):
        merged = self.merge([row("hi", mime="image/webp"), row("hi", source=CASK, mime="image/jpeg")])
        self.assertEqual(len(merged), 2)


class SameTime(unittest.TestCase):
    def test_equal_and_rounded_down_times_match(self):
        self.assertTrue(fm._same_time(1748291945902, 1748291945902))
        self.assertTrue(fm._same_time(1748291945902, 1748291945000))
        self.assertTrue(fm._same_time(1748291945000, 1748291945902))

    def test_two_precise_times_in_one_second_do_not_match(self):
        self.assertFalse(fm._same_time(1748291945900, 1748291945902))

    def test_another_second_does_not_match(self):
        self.assertFalse(fm._same_time(1748291946000, 1748291945902))

    def test_a_rounded_copy_merges_and_keeps_the_precise_time(self):
        light = (1748291945902,) + row("hi")[1:]
        cask = (1748291945000,) + row("hi", source=CASK)[1:]
        merged = fm._merge_across_copies([cask, light], ACCOUNTS, volatile=VOLATILE, times=(0,))
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0][0], 1748291945902)


class MediaBankIndex(unittest.TestCase):
    def test_file_is_found_only_in_its_own_container(self):
        own = "/case/AppGroup/AAA/Library/Application Support/lightspeed-TAMStorage/media_bank/x/persistent/att.1.jpg"
        decoy = "/case/AppGroup/ZZZ/Library/Application Support/lightspeed-TAMStorage/media_bank/x/persistent/att.1.jpg"
        index = fm._media_bank_index([decoy, own])
        container = fm._media_container(LIGHT)
        self.assertEqual(index[(container, "media_bank/x/persistent/att.1.jpg")], own)
        other = fm._media_container(OTHER)
        self.assertNotIn((other, "media_bank/x/persistent/att.1.jpg"), index)

    def test_cask_store_has_no_media_container(self):
        self.assertIsNone(fm._media_container(CASK))


class PersistedPath(unittest.TestCase):
    keys = [("prev-token", "media_bank/prev.1.jpg"), ("att-token", "media_bank/att.1.jpg")]

    def test_attachment_token_is_preferred(self):
        self.assertEqual(fm._persisted_path(self.keys, "att-token", "prev-token"), "media_bank/att.1.jpg")

    def test_preview_token_when_no_content_key(self):
        self.assertEqual(fm._persisted_path(self.keys[:1], None, "prev-token"), "media_bank/prev.1.jpg")

    def test_first_key_when_no_token_matches(self):
        self.assertEqual(fm._persisted_path(self.keys, "x", "y"), "media_bank/prev.1.jpg")

    def test_no_keys(self):
        self.assertEqual(fm._persisted_path([], "x", "y"), "")


class AccountOf(unittest.TestCase):
    def test_both_copy_names(self):
        self.assertEqual(fm._account_of(LIGHT), "123")
        self.assertEqual(fm._account_of(CASK), "123")

    def test_unknown_name_is_its_own_account(self):
        self.assertEqual(fm._account_of("/x/store.db"), "/x/store.db")


SCHEMA = """
CREATE TABLE client_messages (pk INTEGER PRIMARY KEY, thread_pk INTEGER, display_ts_ms INTEGER NOT NULL,
    text TEXT, sender_contact_pk INTEGER, message_content_type INTEGER{local_send});
CREATE TABLE contacts (id INTEGER, name TEXT);
CREATE TABLE fb_transport_contacts (client_contact_pk INTEGER UNIQUE, server_contact_id INTEGER);
CREATE TABLE client_participants (thread_pk INTEGER, contact_pk INTEGER);
CREATE TABLE client_attachments (pk INTEGER PRIMARY KEY, message_pk INTEGER, filename TEXT,
    mime_type TEXT, filesize INTEGER, content_token TEXT, preview_content_token TEXT);
CREATE TABLE client_attachment_store_keys (attachment_pk INTEGER, content_token TEXT, persisted_path TEXT);
CREATE TABLE _user_info (facebook_user_id INTEGER);
"""


def make_store(path, local_send, thread_pk, contact_base, messages, participants=True, attachment=None):
    """A minimal msys store: owner 100, peer 200, client contact keys contact_base + 0/1."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA.format(local_send=", local_send_ts_ms INTEGER" if local_send else ""))
        db.execute("INSERT INTO _user_info VALUES (100)")
        db.executemany("INSERT INTO contacts VALUES (?, ?)", [(100, "Owner"), (200, "Peer")])
        db.executemany("INSERT INTO fb_transport_contacts VALUES (?, ?)",
                       [(contact_base, 100), (contact_base + 1, 200)])
        if participants:
            db.executemany("INSERT INTO client_participants VALUES (?, ?)",
                           [(thread_pk, contact_base), (thread_pk, contact_base + 1)])
        for pk, ts, text, sender, local in messages:
            if local_send:
                db.execute("INSERT INTO client_messages VALUES (?, ?, ?, ?, ?, 1, ?)",
                           (pk, thread_pk, ts, text, contact_base + sender, local))
            else:
                db.execute("INSERT INTO client_messages VALUES (?, ?, ?, ?, ?, 1)",
                           (pk, thread_pk, ts, text, contact_base + sender))
        if attachment:
            message_pk, keys = attachment
            db.execute("INSERT INTO client_attachments VALUES (1, ?, NULL, 'image/jpeg', 10, 'att', 'prev')",
                       (message_pk,))
            db.executemany("INSERT INTO client_attachment_store_keys VALUES (1, ?, ?)", keys)
        db.commit()
    return str(path)


class ExtractorOnFixtureStores(unittest.TestCase):
    """Runs facebook_messenger_client_chats itself over two synthetic copies."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_artifact(self, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(p).replace(chr(92), "/"))
        with mock.patch.object(fm, "check_in_media", lambda path, name: "media:" + path):
            return fm.facebook_messenger_client_chats.__wrapped__(context)

    def light(self, name="AAA"):
        return self.root / name / "Library/Application Support"

    def test_two_copies_merge_by_participants_and_keep_close_messages_apart(self):
        light = make_store(self.light() / "lightspeed-userDatabases/123.db", True, 7, 500,
                           [(1, 1748291945001, "ok", 1, None), (2, 1748291945900, "ok", 0, 1748291945900)])
        cask = make_store(self.root / "BBB/cask/+123/FBMessagingMailboxCaskStore/2/fb-msys-123.db",
                          False, 42, 900, [(1, 1748291945001, "ok", 1, None), (2, 1748291945902, "ok", 0, None)])
        headers, rows, source = self.run_artifact([light, cask])
        self.assertEqual(source.split("\n"), [p.replace(chr(92), "/") for p in (light, cask)])
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        participants = names.index("Thread Participant IDs")
        self.assertEqual({row[participants] for row in rows}, {"100, 200"})
        # The received message is in both copies and merges; the sent one differs by 2 ms.
        self.assertEqual(len(rows), 3)
        merged = [row for row in rows if ";" in row[-1]]
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0][names.index("Message Direction")], "Received")
        sent = sorted(row[names.index("Local Send Timestamp")] != "" for row in rows
                      if row[names.index("Message Direction")] == "Sent")
        self.assertEqual(sent, [False, True])

    def test_thread_without_participants_never_merges(self):
        light = make_store(self.light() / "lightspeed-userDatabases/123.db", True, 7, 500,
                           [(1, 1748291945001, "ok", 1, None)], participants=False)
        cask = make_store(self.root / "BBB/cask/+123/FBMessagingMailboxCaskStore/2/fb-msys-123.db",
                          False, 7, 500, [(1, 1748291945001, "ok", 1, None)], participants=False)
        _headers, rows, _source = self.run_artifact([light, cask])
        self.assertEqual(len(rows), 2)

    def test_media_falls_back_to_the_preview_present_in_the_same_container(self):
        prev = "media_bank/AdvancedCrypto/123/persistent/prev.1.jpg"
        light = make_store(self.light() / "lightspeed-userDatabases/123.db", True, 7, 500,
                           [(1, 1748291945001, "", 1, None)],
                           attachment=(1, [("att", "media_bank/AdvancedCrypto/123/persistent/att.1.jpg"),
                                           ("prev", prev)]))
        own = self.light() / "lightspeed-TAMStorage" / prev
        decoy = self.light("ZZZ") / "lightspeed-TAMStorage" / prev
        for media in (own, decoy):
            media.parent.mkdir(parents=True, exist_ok=True)
            media.write_bytes(b"x")
        headers, rows, _source = self.run_artifact([light, str(decoy), str(own)])
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(rows[0][names.index("Image")], "media:" + str(own))
        self.assertEqual(rows[0][names.index("Attachment Persisted Path")], prev)


if __name__ == "__main__":
    unittest.main()
