"""Proton Mail takes its keys from the keychain passed with --keychain or found in the extraction (scripts/ios_keychain),
falls back to a plist placed in scripts/keychain/ (also when that keychain lacks the main key), and runs without any
keychain. Every keychain here is synthetic."""
import pathlib
import plistlib
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts import ios_keychain  # pylint: disable=wrong-import-position
from scripts.artifacts import protonMail as module  # pylint: disable=wrong-import-position

MAIN, AUTH = b'\x01' * 32, b'\x02' * 48
ENTRIES = [{'svce': 'ch.protonmail', 'acct': 'NoneProtection', 'v_Data': MAIN},
           {'svce': 'ch.protonmail', 'acct': 'authKeychainStoreKeyProtectedWithMainKey', 'v_Data': AUTH},
           {'svce': 'com.example', 'acct': 'NoneProtection', 'v_Data': b'other app'}]


class Context:
    def __init__(self, files):
        self.files = files

    def get_files_found(self):
        return self.files

    @staticmethod
    def get_relative_path(path):
        return pathlib.Path(path).name


class ProtonMailKeychainTest(unittest.TestCase):
    def setUp(self):
        ios_keychain._cache.clear()  # pylint: disable=protected-access
        self.empty = self.folder()  # stands in for scripts/keychain/ holding only readme.txt
        pathlib.Path(self.empty, 'readme.txt').write_text('x', encoding='utf-8')

    def folder(self):
        """A temporary directory removed when the test ends."""
        folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(folder.cleanup)
        return folder.name

    def keychain(self, content):
        path = pathlib.Path(self.folder()) / 'keychain.plist'
        path.write_bytes(plistlib.dumps(content))
        return str(path)

    def values(self, active):
        legacy = pathlib.Path(self.empty, 'protonMail.py')   # Path(__file__).parents[1] / 'keychain'
        with mock.patch.object(module, 'active_keychain_path', return_value=active), \
                mock.patch.object(module, '__file__', str(pathlib.Path(self.empty, 'x', legacy.name))):
            return module._keychain_values()  # pylint: disable=protected-access

    def test_extraction_keychain(self):
        self.assertEqual(self.values(self.keychain({'genp': ENTRIES})),
                         {b'NoneProtection': MAIN, b'authKeychainStoreKeyProtectedWithMainKey': AUTH})

    def test_no_keychain_gives_no_keys(self):
        self.assertEqual(self.values(None), {})
        self.assertEqual(self.values(self.keychain({'genp': ENTRIES[2:]})), {})   # a keychain without Proton Mail entries

    def test_legacy_folder_still_read(self):
        folder = pathlib.Path(self.empty, 'keychain')
        folder.mkdir()
        (folder / 'old.plist').write_bytes(plistlib.dumps(
            [{'svce': 'protonmail', 'acct': b'NoneProtection', 'v_Data': MAIN}]))
        self.assertEqual(self.values(None), {b'NoneProtection': MAIN})

    def test_keychain_without_the_main_key_falls_back_to_the_folder(self):
        folder = pathlib.Path(self.empty, 'keychain')
        folder.mkdir()
        (folder / 'old.plist').write_bytes(plistlib.dumps(
            [{'svce': 'protonmail', 'acct': b'NoneProtection', 'v_Data': MAIN}]))
        self.assertEqual(self.values(self.keychain({'genp': ENTRIES[1:]})), {b'NoneProtection': MAIN})

    def legacy(self, entries):
        folder = pathlib.Path(self.empty, 'keychain')
        folder.mkdir()
        (folder / 'old.plist').write_bytes(plistlib.dumps(entries))

    def test_keychain_with_only_the_main_key_keeps_a_complete_folder_plist(self):
        self.legacy([{'svce': 'protonmail', 'acct': b'NoneProtection', 'v_Data': MAIN},
                     {'svce': 'protonmail', 'acct': b'authKeychainStoreKeyProtectedWithMainKey', 'v_Data': AUTH}])
        self.assertEqual(self.values(self.keychain({'genp': ENTRIES[:1]})),
                         {b'NoneProtection': MAIN, b'authKeychainStoreKeyProtectedWithMainKey': AUTH})

    def test_keychain_with_only_the_main_key_is_used_when_the_folder_is_not_complete(self):
        self.legacy([{'svce': 'protonmail', 'acct': b'NoneProtection', 'v_Data': b'\x03' * 32}])
        self.assertEqual(self.values(self.keychain({'genp': ENTRIES[:1]})), {b'NoneProtection': MAIN})

    def test_unreadable_folder_plist_keeps_the_keychain_main_key(self):
        folder = pathlib.Path(self.empty, 'keychain')
        folder.mkdir()
        (folder / 'old.plist').write_bytes(b'not a plist')
        with mock.patch.object(module, 'logfunc'):
            self.assertEqual(self.values(self.keychain({'genp': ENTRIES[:1]})), {b'NoneProtection': MAIN})
            self.assertEqual(self.values(None), {})

    def test_run_without_keychain(self):
        folder = pathlib.Path(self.folder())
        plist, db = folder / 'group.ch.protonmail.protonmail.plist', folder / 'ProtonMail.sqlite'
        plist.write_bytes(plistlib.dumps({}))
        db.write_bytes(b'')
        with mock.patch.object(module, '_keychain_values', return_value={}), mock.patch.object(module, 'logfunc'):
            _, rows, source = module.protonMail.__wrapped__(Context([str(plist), str(db)]))
        self.assertEqual((rows, source), ([], 'ProtonMail.sqlite'))


if __name__ == '__main__':
    unittest.main()
