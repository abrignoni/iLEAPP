"""findMyBeacons lists every BeaconNamingRecord record with findMySearchpartyd's reader.

The records and the key are synthetic, made here, so no value comes from an extraction. The cases
are a naming record for an owned beacon, one for a shared beacon, one matching neither (still
listed), a shared beacon in another searchpartyd folder (not joined), a record that does not verify
with the key, the run without a keychain (no rows, the naming records
still listed as sources) and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import pathlib
import plistlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from Crypto.Cipher import AES

from scripts.artifacts import findMyBeacons as module
from scripts.artifacts import findMySearchpartyd

KEY = bytes(range(32))
STORE = 'private/var/mobile/Library/com.apple.icloud.searchpartyd'


def sealed(document, key=KEY):
    nonce = os.urandom(16)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    ciphertext, tag = cipher.encrypt_and_digest(plistlib.dumps(document, fmt=plistlib.PlistFormat.FMT_BINARY))
    return plistlib.dumps([nonce, tag, ciphertext], fmt=plistlib.PlistFormat.FMT_BINARY)


class FindMyBeaconNamesTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _record(self, image, folder, name, document, key=KEY):
        path = self.root / image / STORE / folder / f'{name}.record'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(sealed(document, key))
        return str(path)

    def _rel(self, path):
        return pathlib.Path(path).relative_to(self.root).as_posix()

    def _run(self, paths, keys):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)
        with mock.patch.object(findMySearchpartyd, '_beacon_store_keys', return_value=keys):
            return module.findMyBeaconNames.__wrapped__(context)

    def _paths(self):
        owned = self._record('a', 'OwnedBeacons', 'B1', {'identifier': 'B1-AAAA'})
        shared = self._record('a', 'SharedBeacons', 'B2', {'identifier': 'B2-BBBB'})
        elsewhere = self._record('b', 'SharedBeacons', 'B3', {'identifier': 'B3-CCCC'})
        keys = self._record('a', 'BeaconNamingRecord', 'N1', {
            'associatedBeacon': 'b1-aaaa', 'name': 'Keys', 'emoji': '\U0001F511', 'roleId': 3, 'identifier': 'N1'})
        bag = self._record('a', 'BeaconNamingRecord', 'N2', {
            'associatedBeacon': 'B2-BBBB', 'name': 'Bag', 'identifier': 'N2'})
        lone = self._record('a', 'BeaconNamingRecord', 'N3', {
            'associatedBeacon': 'B3-CCCC', 'name': 'Wallet', 'emoji': '$null', 'identifier': 'N3'})
        broken = self._record('a', 'BeaconNamingRecord', 'N4', {'name': 'Other'}, key=bytes(32))
        return (keys, bag, lone, broken), [owned, shared, elsewhere, keys, bag, lone, broken]

    def test_every_naming_record(self):
        (keys, bag, lone, broken), paths = self._paths()
        _, rows, source = self._run(paths, [KEY])
        self.assertEqual(rows, [
            ('Keys', '\U0001F511', 3, 'b1-aaaa', 'OwnedBeacons', 'N1', self._rel(keys)),
            ('Bag', '', '', 'B2-BBBB', 'SharedBeacons', 'N2', self._rel(bag)),
            ('Wallet', '', '', 'B3-CCCC', '', 'N3', self._rel(lone)),
        ])
        self.assertEqual(source, '\n'.join([keys, bag, lone, broken]))

    def test_no_keychain_gives_no_rows_but_the_sources(self):
        naming, paths = self._paths()
        _, rows, source = self._run(paths, None)
        self.assertEqual((rows, source), ([], '\n'.join(naming)))

    def test_the_path_patterns(self):
        base = 'x/private/var/mobile/Library/com.apple.icloud.searchpartyd/'
        for artifact in module.__artifacts_v2__.values():
            patterns = artifact['paths']
            for folder in ('BeaconNamingRecord', 'OwnedBeacons', 'SharedBeacons'):
                self.assertTrue(any(fnmatch.fnmatch(f'{base}{folder}/N1.record', p) for p in patterns), folder)
                self.assertFalse(any(fnmatch.fnmatch(f'{base}{folder}/N1.record.bak', p) for p in patterns))
                self.assertFalse(any(fnmatch.fnmatch(f'{base}{folder}Old/N1.record', p) for p in patterns))


if __name__ == '__main__':
    unittest.main()
