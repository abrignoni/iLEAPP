"""Tests for the helpers behind facebook_messenger_client_chats.

They prove the module's own rules on synthetic values: a row merges only with a row
from another copy of the same account, media is found by container and recorded path,
and the store key whose token is the attachment's own is preferred. They say nothing
about what the app stores; that is measured in the artifact's notes.

Run from an iLEAPP checkout:
    python -m unittest discover -s admin/test/scripts -p "test_facebook_messenger*.py"
"""
# pylint: disable=protected-access  # the tests call the module's helpers directly

import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
