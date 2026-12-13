"""The keychain artifacts read a keychain the examiner supplies with --keychain in place of the extraction's own.

The keychains are synthetic plists written to a temporary folder. The keychain path the run
was given (Context.get_keychain_path) is patched to return the synthetic file. The Wi-Fi
artifact is run with and without a supplied keychain and a zip's <UDID>_keychain.plist sidecar.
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
        for cache in (module._keychain_cache, module._supplied_keychain_cache):  # pylint: disable=protected-access
            cache.clear()
            self.addCleanup(cache.clear)
        self.logged = []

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
        with mock.patch.object(module.ios_keychain.Context, 'get_keychain_path', return_value=supplied), \
                mock.patch.object(module, 'logfunc', self.logged.append):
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
        self.assertEqual(source, 'decrypted_keychain.plist')  # no examiner folder in the source

    def test_an_encrypted_dump_goes_to_the_keychain_entries_parser(self):
        path = self.write('backup_keychain_v2.plist', {'keychainEntries': [],
                                                       'classKeyIdxToUnwrappedMetadataClassKey': {}})
        with mock.patch.object(module, '_parse_teamred_keychain', return_value=([], [], [])) as parser:
            self.run_artifact(module.keychain_wifi, path)
        parser.assert_called_once_with(path, None)

    def sidecar_context(self):
        """A zip input whose own keychain, the sidecar, holds one Wi-Fi record."""
        udid = '0123456789abcdef0123456789abcdef01234567'
        self.write(f'{udid}_keychain.plist', {'genp': [{'agrp': b'apple', 'svce': b'AirPort',
                                                        'acct': b'SidecarNet', 'v_Data': b'pw2'}]})
        return self.zip_context(f'{udid}_files_full.zip')

    def test_a_supplied_file_that_is_not_a_readable_dump_leaves_the_extraction_keychain(self):
        itunes = {'keybag-uuid': 'x', 'genp': [{'v_Data': b'cipher', 'v_PersistentRef': b'genp'}], 'inet': []}
        for name, content in (('settings.plist', {'SomeSetting': True}),
                              ('settings_with_keys.plist', {'keys': ['one', 'two']}),
                              ('a_list.plist', ['one']),
                              ('no_class_keys.plist', {'keychainEntries': []}),
                              ('keychain-backup.plist', itunes),
                              ('renamed_backup.plist', itunes)):
            with self.subTest(name=name):
                self.logged.clear()
                supplied = self.write(name, content)
                context = self.sidecar_context()
                for _ in range(2):
                    _, rows, _ = self.run_artifact(module.keychain_wifi, supplied, context)
                    self.assertEqual([row[2] for row in rows], ['SidecarNet'])
                _, rows, _ = self.run_artifact(module.keychain_generic, supplied, context)
                self.assertEqual([row[4] for row in rows], ['SidecarNet'])
                self.assertEqual(len([line for line in self.logged if name in line and 'not used' in line]), 1)

    def test_a_supplied_dump_without_records_is_used_and_logged(self):
        for name, content in (('empty.plist', {'genp': [], 'inet': [], 'keys': []}),
                              ('empty_v2.plist', {'keychainEntries': [],
                                                  'classKeyIdxToUnwrappedMetadataClassKey': {}})):
            with self.subTest(name=name):
                supplied = self.write(name, content)
                _, rows, source = self.run_artifact(module.keychain_wifi, supplied, self.sidecar_context())
                self.assertEqual((rows, source), ([], name))
                self.assertTrue(any(name in line and 'gave no records' in line for line in self.logged))

    def test_the_metadata_table_reads_the_supplied_keychain(self):
        _, rows, source = self.run_artifact(module.keychain_generic, self.decrypted_dump(), self.sidecar_context())
        self.assertEqual([(row[2], row[4]) for row in rows],
                         [('genp', 'TestNet'), ('genp', 'one'), ('inet', 'someone')])
        self.assertEqual(source, 'decrypted_keychain.plist')

    def test_no_keychain_gives_no_rows(self):
        _, rows, source = self.run_artifact(module.keychain_wifi, None)
        self.assertEqual((rows, source), ([], ''))

    def test_a_supplied_keychain_that_does_not_exist_gives_no_rows(self):
        missing = os.path.join(self.root, 'no_such_keychain.plist')
        _, rows, _ = self.run_artifact(module.keychain_wifi, missing)
        self.assertEqual(rows, [])
        self.assertTrue(any('no_such_keychain.plist' in line and 'not used' in line for line in self.logged))

    def test_the_supplied_keychain_is_read_before_the_sidecar_of_a_zip(self):
        context = self.sidecar_context()
        _, rows, _ = self.run_artifact(module.keychain_wifi, self.decrypted_dump(), context)
        self.assertEqual([row[2] for row in rows], ['TestNet'])
        _, rows, source = self.run_artifact(module.keychain_wifi, None, context)
        self.assertEqual([row[2] for row in rows], ['SidecarNet'])
        self.assertTrue(source.endswith('_keychain.plist'))

    def test_a_zip_without_a_sidecar_reads_the_supplied_keychain(self):
        context = self.zip_context('0123456789abcdef0123456789abcdef01234567_files_full.zip')
        _, rows, _ = self.run_artifact(module.keychain_wifi, self.decrypted_dump(), context)
        self.assertEqual([row[2] for row in rows], ['TestNet'])

    def test_a_zip_without_a_sidecar_or_a_supplied_keychain_gives_no_rows(self):
        context = self.zip_context('0123456789abcdef0123456789abcdef01234567_files_full.zip')
        _, rows, source = self.run_artifact(module.keychain_wifi, None, context)
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
