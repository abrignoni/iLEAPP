"""Use invented record metadata to verify report scope and identifier labels."""
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from scripts.artifacts import keychain as module


class KeychainMetadataTest(unittest.TestCase):
    def render(self, generic=(), internet=()):
        records = (internet, generic, [], "example.plist")
        with patch.object(module, "parse_keychain", return_value=records):
            headers, rows, source = module.keychain_generic.__wrapped__(object())
        self.assertEqual(source, "example.plist")
        self.assertEqual(headers[:2], (("Created", "datetime"), ("Modified", "datetime")))
        self.assertEqual(headers[2:], ("Class", "Service / Server", "Account", "Access Group",
                                       "Base64 Fields", "Tombstoned"))
        return rows

    def test_only_inventory_fields(self):
        generic = {"svce": "Example service", "acct": "Example account", "agrp": "Example group",
                   "cdat": "20260102030405Z", "mdat": "20260203040506Z", "tomb": 1,
                   "v_Data": "omit-this-marker", "labl": "omit-this-marker", "desc": "omit-this-marker"}
        internet = {"srvr": "example.invalid", "acct": "B", "tomb": 0}
        rows = self.render([generic], [internet])
        self.assertEqual(rows, [
            (datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
             datetime(2026, 2, 3, 4, 5, 6, tzinfo=timezone.utc),
             "genp", "Example service", "Example account", "Example group", "", True),
            (None, None, "inet", "example.invalid", "B", "", "", False)])
        self.assertNotIn("omit-this-marker", repr(rows))

    def test_binary_identifiers_and_literal_text_stay_distinct(self):
        blob = bytes([0, 1])
        text = "AAE="
        rows = self.render([{"acct": blob}, {"acct": text}],
                           [{"srvr": blob, "agrp": blob}, {"srvr": text, "agrp": text}])
        self.assertEqual([row[4] for row in rows[:2]], [text, text])
        self.assertEqual([row[6] for row in rows], ["Account", "", "Service / Server, Access Group", ""])
        self.assertEqual(len(set(rows)), 4)

    def test_no_records(self):
        self.assertEqual(self.render(), [])
