"""The zip seeker reads Deflate64 members, the method KAPE triage zips use."""
# These tests reach the decoder hook and the skip-reason helper directly.
# pylint: disable=protected-access
import os
from pathlib import Path
import random
import shutil
import struct
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import scripts.search_files as sf  # pylint: disable=wrong-import-position

FIXTURE = REPO_ROOT / 'admin' / 'test' / 'fixtures' / 'zip_deflate64' / 'deflate64.zip'
SOFTWARE = 'C/Windows/System32/config/SOFTWARE'
NOTES = 'C/Windows/notes.txt'


def expected_software():
    """Rebuild the fixture's SOFTWARE member, as its README describes."""
    rng = random.Random(20261207)
    block = bytes(rng.getrandbits(8) for _ in range(40000))
    return block + b'\x00' * 1000 + block


class Deflate64FixtureTests(unittest.TestCase):
    def test_the_fixture_is_deflate64_and_needs_the_long_window(self):
        with zipfile.ZipFile(FIXTURE) as archive:
            info = archive.getinfo(SOFTWARE)
        self.assertEqual(info.compress_type, sf._ZIP_DEFLATE64)
        # Deflate's 32 KiB window cannot reach the repeat, so it would not compress.
        self.assertLess(info.compress_size, len(expected_software()) * 0.6)


@unittest.skipIf(sf.inflate64 is None, 'inflate64 is not installed')
class Deflate64SeekerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='leapp_seeker_zip_deflate64_')
        self.zip_path = os.path.join(self.tmp, 'triage.zip')
        shutil.copyfile(FIXTURE, self.zip_path)
        self.data_folder = os.path.join(self.tmp, 'data')
        self.log = []
        patcher = mock.patch.object(sf, 'logfunc', lambda message='': self.log.append(message))
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _search(self, pattern):
        seeker = sf.FileSeekerZip(self.zip_path, self.data_folder)
        self.addCleanup(seeker.cleanup)
        return seeker.search(pattern)

    def test_deflate64_members_are_staged_with_their_bytes(self):
        found = self._search('*/config/SOFTWARE')
        self.assertEqual(len(found), 1)
        self.assertEqual(Path(found[0]).read_bytes(), expected_software())
        found = self._search('*/notes.txt')
        self.assertEqual(Path(found[0]).read_bytes(), b'line of text for a second member\n' * 400)
        self.assertFalse([line for line in self.log if 'skipped' in line], self.log)

    def test_a_damaged_member_is_skipped_and_logged_not_staged(self):
        raw = bytearray(Path(self.zip_path).read_bytes())
        with zipfile.ZipFile(self.zip_path) as archive:
            info = archive.getinfo(SOFTWARE)
        name_len, extra_len = struct.unpack('<HH', raw[info.header_offset + 26:info.header_offset + 30])
        start = info.header_offset + 30 + name_len + extra_len
        raw[start + info.compress_size // 2] ^= 0x10
        Path(self.zip_path).write_bytes(bytes(raw))

        self.assertEqual(self._search('*/config/SOFTWARE'), [])
        self.assertTrue(any(line.startswith('Could not extract corrupt zip member, skipped: ' + SOFTWARE)
                            for line in self.log), self.log)
        self.assertFalse(os.path.exists(os.path.join(self.data_folder, *SOFTWARE.split('/'))))

    def test_an_inflate64_error_is_reported_as_a_bad_zip(self):
        decompressor = sf._Deflate64Decompressor()
        with mock.patch.object(decompressor, '_inflater') as inflater:
            inflater.inflate.side_effect = ValueError('error code is -3')
            with self.assertRaises(zipfile.BadZipFile):
                decompressor.decompress(b'\x00')
        self.assertTrue(issubclass(zipfile.BadZipFile, sf._ZIP_MEMBER_ERRORS))

    def test_the_hook_is_installed_once_and_leaves_other_methods_alone(self):
        hook = zipfile._get_decompressor
        sf._add_deflate64_to_zipfile()
        self.assertIs(zipfile._get_decompressor, hook)
        self.assertIsNone(zipfile._get_decompressor(zipfile.ZIP_STORED))
        with self.assertRaises(NotImplementedError):
            zipfile._get_decompressor(99)


class SkipReasonTests(unittest.TestCase):
    def test_an_unsupported_feature_is_not_called_corrupt(self):
        # zipfile's own NotImplementedError texts: a method, strong encryption, a version.
        for ex in (NotImplementedError('compression type 9 (deflate64)'),
                   NotImplementedError('strong encryption (flag bit 6)'),
                   NotImplementedError('zip file version 6.3')):
            self.assertEqual(sf._zip_member_skip_reason(ex),
                             'Could not extract zip member, unsupported zip feature, skipped')
        for ex in (zipfile.BadZipFile('Bad CRC-32'), RuntimeError('encrypted')):
            self.assertEqual(sf._zip_member_skip_reason(ex), 'Could not extract corrupt zip member, skipped')


if __name__ == '__main__':
    unittest.main()
