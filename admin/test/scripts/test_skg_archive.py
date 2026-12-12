"""SKG Archive matches the file names the iOS 18.0 images use and maps the shared-item keys.

The pattern for the skg_archive-<UUID> files under NSFileProtectionComplete was commented out,
so the iOS 18.0 images gave no rows and no test noticed. The six kMDItemUserSharedReceived keys
are filled on one image only, so a misspelled key would also go unnoticed. The two decoders are
replaced here: the records are made up, and the test covers what the artifact does with them.
"""
import datetime
import fnmatch
import os
import tempfile
import unittest
from unittest import mock

from scripts.artifacts import skg_archive
from scripts.context import Context

INDEX = 'root/private/var/mobile/Library/Metadata/CoreSpotlight/SpotlightKnowledge/index.V2'
UUID = '550E4CE8-9B02-4908-A2E5-8CA81748F454'
PREFIX = 'kMDItemUserSharedReceived'
SHARED = {
    'Date': datetime.datetime(2024, 1, 2, 3, 4, 5),
    'Sender': 'made-up sender',
    'SenderHandle': 'sender@example.com',
    'Recipient': 'made-up recipient',
    'RecipientHandle': 'recipient@example.com',
    'Transport': 'com.example.transport',
}


class SkgArchiveTest(unittest.TestCase):

    def tearDown(self):
        Context.clear()

    def rows(self, *attributes):
        """The artifact's rows for these attribute sets, each a dict keyed by header name."""
        records = [['made-up', number, item] for number, item in enumerate(attributes)]
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, f'skg_archive-{UUID}')
            with open(path, 'wb') as archive:
                archive.write(b'made-up')
            Context.clear()
            Context.set_data_folder(folder)
            Context.set_files_found([path])
            with mock.patch.object(skg_archive.nd, 'deserialize_plist_from_string',
                                   return_value=[{'attributes': {'container': r}} for r in records]), \
                    mock.patch.object(skg_archive.mdplist, 'loads', side_effect=lambda record: record):
                headers, rows, _ = skg_archive.skg_archive.__wrapped__(Context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows]

    def test_each_archive_file_is_matched_once(self):
        patterns = skg_archive.__artifacts_v2__['skg_archive']['paths']
        for name in (
                f'archives/NSFileProtectionComplete/skg_archive-{UUID}',
                f'archives/NSFileProtectionCompleteUntilFirstUserAuthentication/skg_archive-{UUID}',
                'archives/NSFileProtectionComplete/skg_archive.V2.1',
                'keyphrases/NSFileProtectionComplete/skg_archive.V2.1'):
            with self.subTest(name=name):
                matches = [p for p in patterns if fnmatch.fnmatchcase(f'{INDEX}/{name}', p)]
                self.assertEqual(len(matches), 1, matches)

    def test_each_shared_item_value_is_under_its_own_header(self):
        row, = self.rows({PREFIX + key: [value] for key, value in SHARED.items()})

        self.assertEqual({key: row[PREFIX + key] for key in SHARED}, SHARED)

    def test_a_record_without_the_shared_item_keys_is_blank_there(self):
        row, = self.rows({'_kMDItemBundleID': 'com.example.app'})

        self.assertEqual(row['_kMDItemBundleID'], 'com.example.app')
        self.assertEqual({key: row[PREFIX + key] for key in SHARED}, dict.fromkeys(SHARED))

    def test_a_longer_list_gives_the_first_date_and_every_text_value(self):
        later = SHARED['Date'] + datetime.timedelta(days=1)
        row, = self.rows({PREFIX + 'Date': [SHARED['Date'], later], PREFIX + 'Recipient': ['a', 'b']})

        self.assertEqual(row[PREFIX + 'Date'], SHARED['Date'])
        self.assertEqual(row[PREFIX + 'Recipient'], 'a, b')


if __name__ == '__main__':
    unittest.main()
