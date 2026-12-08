"""Artifact paths match whatever their case under a Windows volume root, and exactly
everywhere else, on every host."""
import os
from pathlib import Path
import shutil
import sys
import tarfile
import tempfile
import unittest
from unittest import mock
import io
import zipfile

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import scripts.search_files as sf  # pylint: disable=wrong-import-position

# A KAPE triage of a Windows volume beside a folder that is not one. KAPE keeps the
# case the disk had, here lowercase where the patterns are not.
MEMBERS = {
    'C/$MFT': b'mft',
    'C/Windows/System32/winevt/logs/Security.evtx': b'security',
    'C/Windows/prefetch/CMD.EXE-0BD30981.pf': b'prefetch',
    'C/Users/u/AppData/Roaming/Microsoft/Windows/PowerShell/PSReadline/ConsoleHost_history.txt': b'history',
    'phone/data/system/packages.xml': b'packages',
}
SECURITY = '*/Windows/System32/winevt/Logs/Security.evtx'
PREFETCH = '*/Windows/Prefetch/*.pf'
PSREADLINE = '*/AppData/Roaming/Microsoft/Windows/PowerShell/PSReadLine/*_history.txt'
PACKAGES = '*/data/system/Packages.xml'


class WindowsVolumeRootTests(unittest.TestCase):
    def test_an_ntfs_metafile_marks_its_folder(self):
        self.assertEqual(sf.windows_volume_roots(['C/$MFT', 'C/x']), ('C/',))
        self.assertEqual(sf.windows_volume_roots(['/C/$Boot']), ('C/',))
        self.assertEqual(sf.windows_volume_roots(['vol/$Extend/']), ('vol/',))
        self.assertEqual(sf.windows_volume_roots(['$Secure_$SDS']), ('',))

    def test_the_system_folders_mark_their_volume(self):
        self.assertEqual(sf.windows_volume_roots(['WINDOWS/system32/CONFIG/SAM']), ('',))
        self.assertEqual(
            sf.windows_volume_roots(['uploads/auto/C%3A/Windows/System32/winevt/Logs/System.evtx']),
            ('uploads/auto/C%3A/',))

    def test_a_system_folder_entry_marks_its_volume(self):
        # A tar names a folder without the trailing slash.
        self.assertEqual(sf.windows_volume_roots(['C/Windows/System32/config']), ('C/',))
        self.assertEqual(sf.windows_volume_roots(['C/Windows/System32/winevt/']), ('C/',))

    def test_the_root_keeps_its_names_when_lowercasing_changes_their_length(self):
        # 'İ'.lower() is two code points, so offsets into a lowered path drift.
        self.assertEqual(sf.windows_volume_roots(['İ/$MFT']), ('İ/',))
        self.assertEqual(sf.windows_volume_roots(['İİ/C/Windows/System32/config/SAM']),
                         ('İİ/C/',))

    def test_nothing_else_is_a_root(self):
        self.assertEqual(sf.windows_volume_roots([
            'data/data/com.app/databases/a.db', 'private/var/mobile/Library/x.plist',
            'MyWindows/System32/config/SAM', 'home/u/$MFT.txt']), ())


class MatchFormTests(unittest.TestCase):
    def test_case_is_kept_and_windows_separators_turn(self):
        sf.match_form.cache_clear()
        self.addCleanup(sf.match_form.cache_clear)
        self.assertEqual(sf.match_form('A/B.TXT'), 'A/B.TXT')
        sf.match_form.cache_clear()
        with mock.patch.object(sf.os, 'sep', '\\'):
            self.assertEqual(sf.match_form('A\\B.TXT'), 'A/B.TXT')


class SeekerTests(unittest.TestCase):
    """The same input through the zip, tar and folder seekers."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='leapp_path_case_')
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def _zip(self, members):
        path = os.path.join(self.tmp, 'input.zip')
        with zipfile.ZipFile(path, 'w') as out:
            for name, data in members.items():
                out.writestr(name, data)
        return sf.FileSeekerZip(path, os.path.join(self.tmp, 'zip_data'))

    def _tar(self, members):
        path = os.path.join(self.tmp, 'input.tar')
        with tarfile.open(path, 'w') as out:
            for name, data in members.items():
                info = tarfile.TarInfo(name)
                info.size = len(data)
                out.addfile(info, io.BytesIO(data))
        return sf.FileSeekerTar(path, os.path.join(self.tmp, 'tar_data'))

    def _dir(self, members):
        root = os.path.join(self.tmp, 'input')
        for name, data in members.items():
            target = os.path.join(root, *name.split('/'))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, 'wb') as out:
                out.write(data)
        return sf.FileSeekerDir(root, os.path.join(self.tmp, 'dir_data'))

    def _seekers(self, members):
        for make in (self._zip, self._tar, self._dir):
            seeker = make(members)
            self.addCleanup(seeker.cleanup)
            yield make.__name__, seeker

    @staticmethod
    def _staged_bytes(seeker, pattern):
        return sorted(Path(p).read_bytes() for p in seeker.search(pattern) if os.path.isfile(p))

    def test_paths_under_a_windows_root_match_whatever_their_case(self):
        for kind, seeker in self._seekers(MEMBERS):
            with self.subTest(seeker=kind):
                self.assertEqual(self._staged_bytes(seeker, SECURITY), [b'security'])
                self.assertEqual(self._staged_bytes(seeker, PREFETCH), [b'prefetch'])
                self.assertEqual(self._staged_bytes(seeker, PSREADLINE), [b'history'])

    def test_paths_outside_it_match_exactly(self):
        for kind, seeker in self._seekers(MEMBERS):
            with self.subTest(seeker=kind):
                self.assertEqual(self._staged_bytes(seeker, PACKAGES), [])
                self.assertEqual(self._staged_bytes(seeker, '*/data/system/packages.xml'),
                                 [b'packages'])

    def test_without_a_marker_nothing_folds(self):
        members = {name: data for name, data in MEMBERS.items() if name != 'C/$MFT'
                   and 'System32' not in name}
        for kind, seeker in self._seekers(members):
            with self.subTest(seeker=kind):
                self.assertEqual(self._staged_bytes(seeker, PSREADLINE), [])
                self.assertEqual(self._staged_bytes(seeker, PREFETCH), [])

    def test_finder_metadata_in_a_zip_is_not_a_root(self):
        members = {'__MACOSX/Windows/System32/config/._SAM': b'finder',
                   'phone/Windows/prefetch/CMD.EXE-0BD30981.pf': b'prefetch'}
        seeker = self._zip(members)
        self.addCleanup(seeker.cleanup)
        self.assertEqual(seeker._fold_roots, ())  # pylint: disable=protected-access
        self.assertEqual(self._staged_bytes(seeker, PREFETCH), [])

    def test_peek_matches_what_search_matches(self):
        for kind, seeker in self._seekers(MEMBERS):
            for pattern in (SECURITY, PREFETCH, PSREADLINE, PACKAGES):
                with self.subTest(seeker=kind, pattern=pattern):
                    peeked = sorted(p.head for p in seeker.peek(pattern))
                    self.assertEqual(peeked, self._staged_bytes(seeker, pattern))


class SingleFileTests(unittest.TestCase):
    def test_the_chosen_file_matches_whatever_its_case(self):
        tmp = tempfile.mkdtemp(prefix='leapp_path_case_file_')
        self.addCleanup(shutil.rmtree, tmp, True)
        path = os.path.join(tmp, 'security.evtx')
        Path(path).write_bytes(b'security')
        seeker = sf.FileSeekerFile(path, os.path.join(tmp, 'data'))
        self.assertEqual(len(seeker.search(SECURITY)), 1)



class ItunesBackupTests(unittest.TestCase):
    """An iOS backup's paths match case for case, on every host."""

    def test_backup_paths_match_exactly(self):
        seeker = object.__new__(sf.FileSeekerItunes)
        seeker._all_files = {  # pylint: disable=protected-access
            'private/var/mobile/Library/Preferences/com.apple.MobileSMS.plist': 'a1',
            'private/var/mobile/Library/Preferences/com.apple.mobileSMS.plist': 'b2'}
        self.assertEqual(
            seeker._matching_keys('*/Preferences/com.apple.MobileSMS.plist'),  # pylint: disable=protected-access
            ['private/var/mobile/Library/Preferences/com.apple.MobileSMS.plist'])

    def test_keys_joined_on_windows_match_exactly(self):
        # On Windows the seeker joins the domain's root and the backup's relative
        # path with os.path.join, so a key holds a backslash.
        seeker = object.__new__(sf.FileSeekerItunes)
        seeker._all_files = {  # pylint: disable=protected-access
            'private/var/mobile\\Library/Preferences/com.apple.MobileSMS.plist': 'a1',
            'private/var/mobile\\Library/Preferences/com.apple.mobileSMS.plist': 'b2'}
        sf.match_form.cache_clear()
        self.addCleanup(sf.match_form.cache_clear)
        with mock.patch.object(sf.os, 'sep', '\\'):
            self.assertEqual(
                seeker._matching_keys('*/Preferences/com.apple.MobileSMS.plist'),  # pylint: disable=protected-access
                ['private/var/mobile\\Library/Preferences/com.apple.MobileSMS.plist'])


if __name__ == '__main__':
    unittest.main()
