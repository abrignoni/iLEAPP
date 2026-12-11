"""Keychain Passwords lists the generic and internet password records of the keychain.

The keychain is a synthetic decrypted <UDID>_keychain.plist (inet, genp and keys lists) written
beside a zip input in a temporary folder, where parse_keychain looks for it.
"""
import os
import plistlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.artifacts import keychain as module


class KeychainPasswordsTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        module._keychain_cache.clear()  # pylint: disable=protected-access
        self.addCleanup(module._keychain_cache.clear)  # pylint: disable=protected-access

    def run_dump(self, content):
        udid = '0123456789abcdef0123456789abcdef01234567'
        with open(os.path.join(self.root, f'{udid}_keychain.plist'), 'wb') as fh:
            plistlib.dump(content, fh)
        seeker = object.__new__(module.FileSeekerZip)
        seeker.zip_file = SimpleNamespace(filename=os.path.join(self.root, f'{udid}_files_full.zip'))
        data = os.path.join(self.root, 'data')
        os.makedirs(data, exist_ok=True)
        context = SimpleNamespace(get_seeker=lambda: seeker, get_source_file_path=lambda name: None,
                                  get_files_found=lambda: [], get_relative_path=lambda p: p,
                                  get_data_folder=lambda: data)
        return module.keychain_generic.__wrapped__(context)

    def test_generic_and_internet_records_with_how_data_is_shown(self):
        headers, rows, _ = self.run_dump({
            'genp': [
                {'agrp': b'apple', 'svce': b'AirPort', 'acct': b'TestNet', 'v_Data': b'pw',
                 'cdat': b'20240101000000Z'},
                {'agrp': b'com.example.app', 'svce': b'token', 'acct': b'one', 'v_Data': b'\x00\x01',
                 'tomb': 1},
                {'agrp': b'com.example.app', 'svce': b'literal', 'acct': b'two', 'v_Data': b'AAE='},
            ],
            'inet': [
                {'agrp': b'com.apple.cfnetwork', 'atyp': b'form', 'srvr': b'example.invalid',
                 'acct': b'someone', 'v_Data': b'secret', 'mdat': b'20240202000000Z'},
            ],
            'keys': [],
        })
        self.assertEqual(headers, (('Created', 'datetime'), ('Modified', 'datetime'), 'Class',
                                   'Service / Server', 'Account', 'Access Group', 'Label',
                                   'Description', 'Data', 'Data Shown As', 'Tombstoned'))
        utc = timezone.utc
        self.assertEqual(rows, [
            (datetime(2024, 1, 1, tzinfo=utc), None, 'genp', 'AirPort', 'TestNet', 'apple', '', '', 'pw', 'text',
             False),
            (None, None, 'genp', 'token', 'one', 'com.example.app', '', '', 'AAE=', 'base64', True),
            # the same rendering as the row above, told apart by Data Shown As
            (None, None, 'genp', 'literal', 'two', 'com.example.app', '', '', 'AAE=', 'text', False),
            (None, datetime(2024, 2, 2, tzinfo=utc), 'inet', 'example.invalid', 'someone',
             'com.apple.cfnetwork', '', '', 'secret', 'text', False),
        ])

    def test_no_keychain_gives_no_rows(self):
        context = SimpleNamespace(get_seeker=lambda: None, get_source_file_path=lambda name: None,
                                  get_files_found=lambda: [], get_relative_path=lambda p: p,
                                  get_data_folder=lambda: self.root)
        _, rows, source = module.keychain_generic.__wrapped__(context)
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
