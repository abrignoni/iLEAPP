"""Blocked contacts: the block list's own revision time. Synthetic plist."""
import plistlib
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import blockedContacts

ENTRIES = [
    {'__kCMFItemTypeKey': 0, '__kCMFItemPhoneNumberUnformattedKey': '+15555550100',
     '__kCMFItemPhoneNumberCountryCodeKey': 'us', '__kCMFItemVersionKey': 1},
    {'__kCMFItemTypeKey': 1, '__kCMFItemEmailUnformattedKey': 'blocked@example.com',
     '__kCMFItemVersionKey': 1},
]


def run(block_list):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'com.apple.cmfsyncagent.plist'
        path.write_bytes(plistlib.dumps({'__kCMFBlockListStoreTopLevelKey': block_list}))
        context = SimpleNamespace(get_files_found=lambda: [str(path)])
        return blockedContacts.blockedContacts.__wrapped__(context)


class TestBlockListRevisionTime(unittest.TestCase):
    def test_every_row_carries_the_time_of_the_list(self):
        headers, rows, _ = run({
            '__kCMFBlockListStoreArrayKey': ENTRIES,
            '__kCMFBlockListStoreRevisionTimestampKey': datetime(2024, 1, 2, 3, 4, 5)})
        revised = datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc)
        self.assertEqual(headers[0], ('Block List Revision Timestamp', 'datetime'))
        self.assertEqual(rows, [(revised, '+15555550100', 'us', ''),
                                (revised, '', '', 'blocked@example.com')])

    def test_a_list_without_a_time_still_reports_its_entries(self):
        _, rows, _ = run({'__kCMFBlockListStoreArrayKey': ENTRIES})
        self.assertEqual([row[0] for row in rows], ['', ''])
        self.assertEqual(rows[0][1], '+15555550100')


if __name__ == '__main__':
    unittest.main()
