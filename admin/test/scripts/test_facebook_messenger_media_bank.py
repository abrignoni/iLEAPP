"""Tests for facebook_messenger_media_bank and the metadata_v2 media link.

They prove the module's own rules on synthetic values: a media bank file is linked to an
attachment only by a value a store records (a store key's persisted path, or a
metadata_v2 or advanced_crypto_transport_attachments plaintext_hash equal to the hash in
the file name), only from the lightspeed
store of the same container and account, and only a whole att. or prev. file is shown as
a message's media. They say nothing about what the app stores; that is measured in the
artifacts' notes.

Run from an iLEAPP checkout:
    python -m unittest discover -s admin/test/scripts -p "test_facebook_messenger*.py"
"""
# pylint: disable=protected-access  # the tests call the module's helpers directly

import base64
import hashlib
import json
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


def sha256_b64(data):
    return base64.b64encode(hashlib.sha256(data).digest()).decode("ascii")


def url_safe(standard):
    return standard.replace("+", "-").replace("/", "_").rstrip("=")


# Bytes whose SHA-256 in standard base64 holds both + and /, so the URL-safe mapping is
# exercised. Found by search; asserted below so a change cannot silently weaken the test.
GIF = b"GIF89a-fixture-17"
GIF_HASH = sha256_b64(GIF)
PREVIEW = b"\xff\xd8\xff\xe0preview"
PREVIEW_HASH = sha256_b64(PREVIEW)


class NameHash(unittest.TestCase):
    def test_whole_file_and_piece_forms(self):
        stem = "A" * 43
        self.assertEqual(fm._name_hash(f"att.{stem}.gif"), stem)
        self.assertEqual(fm._name_hash(f"prev.{stem}.jpg"), stem)
        self.assertEqual(fm._name_hash(f"410925005#att.{stem}.mp4"), stem)
        self.assertEqual(fm._name_hash(f"disk-block-file-410925005#att.{stem}.mp4-131072-2"), stem)

    def test_other_names_carry_no_hash(self):
        self.assertIsNone(fm._name_hash("bcb0a72204c2c033babfb4526e094cb6"))
        self.assertIsNone(fm._name_hash("att.short.gif"))
        self.assertIsNone(fm._name_hash("x" + "att." + "A" * 43 + ".gif"))


class MetadataHashes(unittest.TestCase):
    def test_standard_base64_becomes_the_file_name_form(self):
        self.assertTrue(any(c in GIF_HASH for c in "+/"), GIF_HASH)
        value = json.dumps({"1": {"plaintext_hash": GIF_HASH}, "0": {"plaintext_hash": PREVIEW_HASH}})
        self.assertEqual(fm._metadata_hashes(value), [url_safe(PREVIEW_HASH), url_safe(GIF_HASH)])

    def test_values_that_are_not_shaped_as_seen_give_none(self):
        for value in (None, "", "{}", "[]", "not json", json.dumps({"1": "x"}), json.dumps({"1": {}})):
            self.assertEqual(fm._metadata_hashes(value), [], value)


SCHEMA = """
CREATE TABLE client_messages (pk INTEGER PRIMARY KEY, thread_pk INTEGER, display_ts_ms INTEGER NOT NULL,
    text TEXT, sender_contact_pk INTEGER, message_content_type INTEGER, local_send_ts_ms INTEGER);
CREATE TABLE contacts (id INTEGER, name TEXT);
CREATE TABLE fb_transport_contacts (client_contact_pk INTEGER UNIQUE, server_contact_id INTEGER);
CREATE TABLE client_participants (thread_pk INTEGER, contact_pk INTEGER);
CREATE TABLE client_attachments (pk INTEGER PRIMARY KEY, message_pk INTEGER, filename TEXT,
    mime_type TEXT, filesize INTEGER, content_token TEXT, preview_content_token TEXT, metadata_v2 TEXT);
CREATE TABLE client_attachment_store_keys (attachment_pk INTEGER, content_token TEXT, persisted_path TEXT);
CREATE TABLE _user_info (facebook_user_id INTEGER);
"""


def make_store(path, attachments, store_keys=()):
    """Owner 100 and peer 200 on thread 7; attachments are (pk, message_pk, mime, metadata_v2)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA)
        db.execute("INSERT INTO _user_info VALUES (100)")
        db.executemany("INSERT INTO contacts VALUES (?, ?)", [(100, "Owner"), (200, "Peer")])
        db.executemany("INSERT INTO fb_transport_contacts VALUES (?, ?)", [(500, 100), (501, 200)])
        db.executemany("INSERT INTO client_participants VALUES (7, ?)", [(500,), (501,)])
        for pk, message_pk, mime, meta in attachments:
            db.execute("INSERT INTO client_messages VALUES (?, 7, ?, '', 501, 2, NULL)",
                       (message_pk, 1748291945000 + message_pk))
            db.execute("INSERT INTO client_attachments VALUES (?, ?, NULL, ?, 10, ?, ?, ?)",
                       (pk, message_pk, mime, f"c{pk}", f"p{pk}", meta))
        db.executemany("INSERT INTO client_attachment_store_keys VALUES (?, ?, ?)", store_keys)
        db.commit()
    return str(path)


def metadata(*hashes):
    return json.dumps({str(i): {"plaintext_hash": h} for i, h in enumerate(hashes)})


class FixtureTree(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def container(self, name="AAA"):
        return self.root / name / "Library/Application Support"

    def media(self, container, account, name, data):
        path = container / "lightspeed-TAMStorage/media_bank/AdvancedCrypto" / account / "persistent" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def run_artifact(self, function, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(p).replace(chr(92), "/"))
        with mock.patch.object(fm, "check_in_media", lambda path, name: "media:" + path):
            headers, rows, source = getattr(fm, function).__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows], source


class ClientChatsMetadataLink(FixtureTree):
    def test_image_found_by_recorded_hash_in_own_container_and_account_only(self):
        own = self.container()
        store = make_store(own / "lightspeed-userDatabases/123.db",
                           [(1, 1, "image/gif", metadata(GIF_HASH))])
        name = f"att.{url_safe(GIF_HASH)}.gif"
        wanted = self.media(own, "123", name, GIF)
        decoys = [self.media(self.container("ZZZ"), "123", name, GIF),
                  self.media(own, "456", name, GIF)]
        rows, _source = self.run_artifact("facebook_messenger_client_chats", [store] + decoys + [wanted])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Image"], "media:" + wanted)
        self.assertEqual(rows[0]["Attachment Persisted Path"], "")

    def test_a_piece_is_never_the_message_media(self):
        own = self.container()
        video = "V" * 43
        store = make_store(own / "lightspeed-userDatabases/123.db",
                           [(5, 5, "video/mp4", json.dumps({"0": {"plaintext_hash": PREVIEW_HASH},
                                                            "1": {"plaintext_hash": video}}))])
        piece = self.media(own, "123", f"5#att.{video}.mp4", b"\x00\x00\x00\x18ftyp")
        block = self.media(own, "123", f"disk-block-file-5#att.{video}.mp4-131072-1", b"z")
        preview = self.media(own, "123", f"prev.{url_safe(PREVIEW_HASH)}.jpg", PREVIEW)
        rows, _source = self.run_artifact("facebook_messenger_client_chats", [store, piece, block, preview])
        self.assertEqual(rows[0]["Image"], "media:" + preview)

    def test_a_store_key_wins_over_the_hash(self):
        own = self.container()
        keyed = "media_bank/AdvancedCrypto/123/persistent/prev.keyed.jpg"
        store = make_store(own / "lightspeed-userDatabases/123.db",
                           [(1, 1, "image/gif", metadata(GIF_HASH))], [(1, "c1", keyed)])
        hashed = self.media(own, "123", f"att.{url_safe(GIF_HASH)}.gif", GIF)
        keyed_file = self.media(own, "123", "prev.keyed.jpg", b"k")
        rows, _source = self.run_artifact("facebook_messenger_client_chats", [store, hashed, keyed_file])
        self.assertEqual(rows[0]["Image"], "media:" + keyed_file)
        self.assertEqual(rows[0]["Attachment Persisted Path"], keyed)


class MediaBankArtifact(FixtureTree):
    def build(self):
        own = self.container()
        video = "V" * 43
        store = make_store(own / "lightspeed-userDatabases/123.db", [
            (1, 1, "image/gif", metadata(GIF_HASH)),
            (2, 2, "image/jpeg", None),
            (5, 5, "video/mp4", json.dumps({"1": {"plaintext_hash": video}})),
        ], [(2, "c2", "media_bank/AdvancedCrypto/123/persistent/prev.keyed.jpg")])
        files = {
            "gif": self.media(own, "123", f"att.{url_safe(GIF_HASH)}.gif", GIF),
            "keyed": self.media(own, "123", "prev.keyed.jpg", b"k"),
            "piece": self.media(own, "123", f"disk-block-file-5#att.{video}.mp4-131072-1", b"z"),
            "hex": self.media(own, "123", "bcb0a72204c2c033babfb4526e094cb6", b"RIFF"),
            "other_account": self.media(own, "456", f"att.{url_safe(GIF_HASH)}.gif", GIF),
            "decoy": self.media(self.container("ZZZ"), "123", f"att.{url_safe(GIF_HASH)}.gif", GIF),
        }
        cask = make_store(self.root / "BBB/cask/+123/FBMessagingMailboxCaskStore/2/fb-msys-123.db",
                          [(1, 1, "image/gif", metadata(GIF_HASH))])
        return store, cask, files

    def test_every_file_is_a_row_and_links_only_by_recorded_values(self):
        store, cask, files = self.build()
        rows, source = self.run_artifact("facebook_messenger_media_bank",
                                         [store, cask] + list(files.values()))
        by_file = {}
        for row in rows:
            by_file.setdefault(row["Source File"], []).append(row)
        self.assertEqual(sorted(by_file), sorted(p.replace(chr(92), "/") for p in files.values()))
        self.assertTrue(all(len(v) == 1 for v in by_file.values()))

        def one(key):
            return by_file[files[key].replace(chr(92), "/")][0]

        self.assertEqual((one("gif")["Attachment PK"], one("gif")["Linked By"]),
                         (1, "metadata_v2 plaintext_hash"))
        self.assertEqual(one("gif")["Name Hash Matches Content"], "Yes")
        self.assertEqual(one("gif")["Thread Participant IDs"], "100, 200")
        self.assertEqual(one("gif")["Sender ID"], 200)
        self.assertEqual((one("keyed")["Attachment PK"], one("keyed")["Linked By"]),
                         (2, "store key persisted_path"))
        self.assertEqual(one("keyed")["Name Hash Matches Content"], "")
        self.assertEqual((one("piece")["Attachment PK"], one("piece")["Name Hash Matches Content"]),
                         (5, "No"))
        for key in ("hex", "other_account", "decoy"):
            self.assertEqual(one(key)["Attachment PK"], "", key)
            self.assertEqual(one(key)["Linked By"], "", key)
        self.assertEqual(one("other_account")["Account ID"], "456")
        self.assertNotIn(cask.replace(chr(92), "/"), source.split("\n"))
        self.assertIn(store.replace(chr(92), "/"), source.split("\n"))

    def test_a_store_key_links_whatever_the_store_file_is_named(self):
        own = self.container()
        store = make_store(own / "lightspeed-userDatabases/999.db",
                           [(1, 1, "image/gif", metadata(GIF_HASH))],
                           [(1, "c1", "media_bank/AdvancedCrypto/123/persistent/prev.keyed.jpg")])
        keyed = self.media(own, "123", "prev.keyed.jpg", b"k")
        hashed = self.media(own, "123", f"att.{url_safe(GIF_HASH)}.gif", GIF)
        rows, _source = self.run_artifact("facebook_messenger_media_bank", [store, keyed, hashed])
        by_name = {Path(row["Source File"]).name: row for row in rows}
        self.assertEqual(by_name["prev.keyed.jpg"]["Attachment PK"], 1)
        self.assertEqual(by_name[Path(hashed).name]["Attachment PK"], "")

    def test_no_media_bank_files_gives_no_rows(self):
        store, cask, _files = self.build()
        rows, source = self.run_artifact("facebook_messenger_media_bank", [store, cask])
        self.assertEqual((rows, source), ([], ""))


def add_transport(store, rows):
    """advanced_crypto_transport_attachments rows: (client_attachment_pk, plaintext_hash BLOB)."""
    with closing(sqlite3.connect(store)) as db:
        db.execute("CREATE TABLE advanced_crypto_transport_attachments (pk INTEGER PRIMARY KEY "
                   "AUTOINCREMENT, client_attachment_pk INTEGER NOT NULL, plaintext_hash BLOB NOT NULL)")
        db.executemany("INSERT INTO advanced_crypto_transport_attachments "
                       "(client_attachment_pk, plaintext_hash) VALUES (?, ?)", rows)
        db.commit()


class TransportHashLink(FixtureTree):
    def test_transport_hash_links_when_metadata_v2_is_null(self):
        own = self.container()
        store = make_store(own / "lightspeed-userDatabases/123.db", [(1, 1, "image/jpeg", None)])
        add_transport(store, [(1, base64.b64decode(PREVIEW_HASH)), (1, b"short")])
        preview = self.media(own, "123", f"prev.{url_safe(PREVIEW_HASH)}.jpg", PREVIEW)
        other = self.media(own, "456", f"prev.{url_safe(PREVIEW_HASH)}.jpg", PREVIEW)
        rows, _source = self.run_artifact("facebook_messenger_client_chats", [store, other, preview])
        self.assertEqual(rows[0]["Image"], "media:" + preview)
        self.assertEqual(rows[0]["Attachment Persisted Path"], "")
        rows, _source = self.run_artifact("facebook_messenger_media_bank", [store, other, preview])
        by_account = {row["Account ID"]: row for row in rows}
        self.assertEqual(by_account["123"]["Linked By"],
                         "advanced_crypto_transport_attachments plaintext_hash")
        self.assertEqual(by_account["456"]["Linked By"], "")

    def test_both_hashes_are_named_once_each(self):
        own = self.container()
        store = make_store(own / "lightspeed-userDatabases/123.db",
                           [(1, 1, "image/gif", metadata(GIF_HASH))])
        add_transport(store, [(1, base64.b64decode(GIF_HASH)), (1, base64.b64decode(GIF_HASH))])
        gif = self.media(own, "123", f"att.{url_safe(GIF_HASH)}.gif", GIF)
        rows, _source = self.run_artifact("facebook_messenger_media_bank", [store, gif])
        self.assertEqual(rows[0]["Linked By"],
                         "metadata_v2 plaintext_hash; advanced_crypto_transport_attachments plaintext_hash")


if __name__ == "__main__":
    unittest.main()
