"""Proton Mail takes its keys from the keychain passed with --keychain or found in the extraction (scripts/ios_keychain),
falls back to a plist placed in scripts/keychain/, and runs without any keychain."""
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


def keychain(content):
    path = pathlib.Path(tempfile.mkdtemp()) / 'keychain.plist'
    path.write_bytes(plistlib.dumps(content))
    return str(path)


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
        self.empty = tempfile.mkdtemp()  # stands in for scripts/keychain/ holding only readme.txt
        pathlib.Path(self.empty, 'readme.txt').write_text('x', encoding='utf-8')

    def values(self, active):
        legacy = pathlib.Path(self.empty, 'protonMail.py')   # Path(__file__).parents[1] / 'keychain'
        with mock.patch.object(module, 'active_keychain_path', return_value=active), \
                mock.patch.object(module, '__file__', str(pathlib.Path(self.empty, 'x', legacy.name))):
            return module._keychain_values()  # pylint: disable=protected-access

    def test_extraction_keychain(self):
        self.assertEqual(self.values(keychain({'genp': ENTRIES})),
                         {b'NoneProtection': MAIN, b'authKeychainStoreKeyProtectedWithMainKey': AUTH})

    def test_no_keychain_gives_no_keys(self):
        self.assertEqual(self.values(None), {})
        self.assertEqual(self.values(keychain({'genp': ENTRIES[2:]})), {})   # a keychain without Proton Mail entries

    def test_legacy_folder_still_read(self):
        folder = pathlib.Path(self.empty, 'keychain')
        folder.mkdir()
        (folder / 'old.plist').write_bytes(plistlib.dumps(
            [{'svce': 'protonmail', 'acct': b'NoneProtection', 'v_Data': MAIN}]))
        self.assertEqual(self.values(None), {b'NoneProtection': MAIN})

    def test_run_without_keychain(self):
        folder = pathlib.Path(tempfile.mkdtemp())
        plist, db = folder / 'group.ch.protonmail.protonmail.plist', folder / 'ProtonMail.sqlite'
        plist.write_bytes(plistlib.dumps({}))
        db.write_bytes(b'')
        with mock.patch.object(module, '_keychain_values', return_value={}), mock.patch.object(module, 'logfunc'):
            _, rows, source = module.protonMail.__wrapped__(Context([str(plist), str(db)]))
        self.assertEqual((rows, source), ([], 'ProtonMail.sqlite'))


if __name__ == '__main__':
    unittest.main()
