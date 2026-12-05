"""The keychain artifacts read a keychain the examiner supplies, and Keychain Passwords lists its records.

The keychains are synthetic plists written to a temporary folder. The input carries no
keychain of its own, so parse_keychain falls back to ios_keychain.active_keychain_path(),
which is patched to return the synthetic file. Neither the supplied keychain nor a zip's
<UDID>_keychain.plist sidecar has to exist: each case is run with and without it.
"""
import os
import plistlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import keychain as module


class SuppliedKeychainTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        module._keychain_cache.clear()  # pylint: disable=protected-access
        self.addCleanup(module._keychain_cache.clear)  # pylint: disable=protected-access

    def write(self, name, content):
        path = os.path.join(self.root, name)
        with open(path, 'wb') as fh:
            plistlib.dump(content, fh)
        return path

    def context(self):
        return SimpleNamespace(get_seeker=lambda: None, get_source_file_path=lambda name: None,
                               get_files_found=lambda: [], get_relative_path=lambda p: p,
                               get_data_folder=lambda: self.root)

    def zip_context(self, zip_name):
        """A zip input: parse_keychain looks for a <UDID>_keychain.plist sidecar beside it."""
        seeker = object.__new__(module.FileSeekerZip)
        seeker.zip_file = SimpleNamespace(filename=os.path.join(self.root, zip_name))
        data = os.path.join(self.root, 'data')
        os.makedirs(data, exist_ok=True)
        return SimpleNamespace(get_seeker=lambda: seeker, get_source_file_path=lambda name: None,
                               get_files_found=lambda: [], get_relative_path=lambda p: p,
                               get_data_folder=lambda: data)

    def run_artifact(self, func, supplied, context=None):
        with mock.patch.object(module.ios_keychain, 'active_keychain_path', return_value=supplied):
            return func.__wrapped__(context or self.context())

    def decrypted_dump(self):
        return self.write('decrypted_keychain.plist', {
            'genp': [
                {'agrp': b'apple', 'svce': b'AirPort', 'acct': b'TestNet', 'v_Data': b'pw',
                 'cdat': b'20240101000000Z'},
                {'agrp': b'com.example.app', 'svce': b'token', 'acct': b'one', 'v_Data': b'\x00\x01',
                 'tomb': 1},
            ],
            'inet': [
                {'agrp': b'com.apple.cfnetwork', 'atyp': b'form', 'srvr': b'example.invalid',
                 'acct': b'someone', 'v_Data': b'secret', 'mdat': b'20240202000000Z'},
            ],
            'keys': [],
        })

    def test_wifi_reads_the_supplied_keychain(self):
        path = self.decrypted_dump()
        _, rows, source = self.run_artifact(module.keychain_wifi, path)
        self.assertEqual(rows, [(datetime(2024, 1, 1, tzinfo=timezone.utc), None, 'TestNet', 'pw', False)])
        self.assertEqual(source, path)

    def test_keychain_passwords_lists_generic_and_internet_records(self):
        headers, rows, _ = self.run_artifact(module.keychain_generic, self.decrypted_dump())
        self.assertEqual(headers, (('Created', 'datetime'), ('Modified', 'datetime'), 'Class',
                                   'Service / Server', 'Account', 'Access Group', 'Label',
                                   'Description', 'Data', 'Tombstoned'))
        utc = timezone.utc
        self.assertEqual(rows, [
            (datetime(2024, 1, 1, tzinfo=utc), None, 'genp', 'AirPort', 'TestNet', 'apple', '', '', 'pw', False),
            (None, None, 'genp', 'token', 'one', 'com.example.app', '', '', 'AAE=', True),
            (None, datetime(2024, 2, 2, tzinfo=utc), 'inet', 'example.invalid', 'someone',
             'com.apple.cfnetwork', '', '', 'secret', False),
        ])

    def test_an_encrypted_dump_goes_to_the_keychain_entries_parser(self):
        path = self.write('backup_keychain_v2.plist', {'keychainEntries': [],
                                                       'classKeyIdxToUnwrappedMetadataClassKey': {}})
        with mock.patch.object(module, '_parse_teamred_keychain', return_value=([], [], [])) as parser:
            self.run_artifact(module.keychain_generic, path)
        parser.assert_called_once_with(path, None)

    def test_a_supplied_itunes_backup_keychain_is_not_read(self):
        path = self.write('keychain-backup.plist', {'genp': [{'agrp': b'apple', 'svce': b'AirPort'}]})
        _, rows, source = self.run_artifact(module.keychain_generic, path)
        self.assertEqual((rows, source), ([], ''))

    def test_no_keychain_gives_no_rows(self):
        _, rows, source = self.run_artifact(module.keychain_wifi, None)
        self.assertEqual((rows, source), ([], ''))

    def test_a_supplied_keychain_that_does_not_exist_gives_no_rows(self):
        missing = os.path.join(self.root, 'no_such_keychain.plist')
        _, rows, _ = self.run_artifact(module.keychain_generic, missing)
        self.assertEqual(rows, [])

    def test_the_sidecar_of_a_zip_is_read_before_the_supplied_keychain(self):
        udid = '0123456789abcdef0123456789abcdef01234567'
        self.write(f'{udid}_keychain.plist', {'genp': [{'agrp': b'apple', 'svce': b'AirPort',
                                                        'acct': b'SidecarNet', 'v_Data': b'pw2'}]})
        context = self.zip_context(f'{udid}_files_full.zip')
        _, rows, source = self.run_artifact(module.keychain_wifi, self.decrypted_dump(), context)
        self.assertEqual([row[2] for row in rows], ['SidecarNet'])
        self.assertEqual(os.path.basename(source), f'{udid}_keychain.plist')

    def test_a_zip_without_a_sidecar_reads_the_supplied_keychain(self):
        context = self.zip_context('0123456789abcdef0123456789abcdef01234567_files_full.zip')
        _, rows, _ = self.run_artifact(module.keychain_wifi, self.decrypted_dump(), context)
        self.assertEqual([row[2] for row in rows], ['TestNet'])

    def test_a_zip_without_a_sidecar_or_a_supplied_keychain_gives_no_rows(self):
        context = self.zip_context('0123456789abcdef0123456789abcdef01234567_files_full.zip')
        _, rows, source = self.run_artifact(module.keychain_wifi, None, context)
        self.assertEqual((rows, source), ([], ''))

    def test_authors_keep_the_original_credit(self):
        for name, artifact in module.__artifacts_v2__.items():
            self.assertTrue(artifact['author'].startswith('@kobo220'), name)
            self.assertTrue(artifact['author'].endswith('@G33KF, Claude'), name)


if __name__ == '__main__':
    unittest.main()
