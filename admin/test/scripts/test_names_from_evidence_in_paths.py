"""A name read from the evidence must not choose where a file is written.

tcc and logarchive copy members out of a packed sysdiagnose under the names the archive
stores, and some artifacts name an exported file after a value of a database. A stored name
that leads out of the folder made for the copies is refused and logged, a name that is
already taken keeps the first file, and the characters a file name cannot hold are replaced.
"""
import io
import ntpath
import os
import pathlib
import posixpath
import sqlite3
import sys
import tarfile
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import ilapfuncs  # pylint: disable=wrong-import-position
from scripts.artifacts import cloudkitSharing, googleTranslate, logarchive, tcc  # pylint: disable=wrong-import-position
from scripts.artifacts import Ph005HasLocations as ph005  # pylint: disable=wrong-import-position

SD = 'sysdiagnose_2026.01.02_03-04-05-0500_iPhone-OS_iPhone_23A000'
TCC_MEMBER = f'{SD}/logs/Accessibility/TCC.db'
UP = '../' * 6


def _archive(folder, members):
    """A gzipped tar named like a sysdiagnose. members is a list of (stored name, bytes)."""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f'{SD}.tar.gz')
    with tarfile.open(path, 'w:gz') as tar:
        for name, data in members:
            info = tarfile.TarInfo(name)
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    return path


def _tcc_db(folder, client):
    path = os.path.join(folder, 'build.db')
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE access (service TEXT, client TEXT, auth_value INTEGER, '
               'prompt_count INTEGER, last_modified INTEGER)')
    db.execute("INSERT INTO access VALUES ('kTCCServiceCamera', ?, 2, 1, 1767340000)", (client,))
    db.commit()
    db.close()
    data = pathlib.Path(path).read_bytes()
    os.remove(path)
    return data


class CopyPathTests(unittest.TestCase):
    """sysdiagnose_copy_path() under the rules of each system."""

    def check(self, path, folder, names, expected):
        for name in names:
            with self.subTest(name=name):
                got = ilapfuncs.sysdiagnose_copy_path(folder, name, path=path)
                self.assertEqual(got, None if expected is None else path.join(folder, expected))

    def test_names_that_leave_the_folder_are_refused(self):
        self.check(posixpath, '/nowhere/case/copies',
                   ['..', '../x', 'a/../../x', '/../x', 'a/b/../../../copies2/x', '.', '', '/',
                    'a/..'], None)
        for folder in ('C:\\case\\copies', '\\\\?\\C:\\case\\copies', '\\\\server\\share\\copies'):
            self.check(ntpath, folder,
                       ['..', '../x', '..\\x', 'a\\..\\..\\x', 'a/..\\../x', '\\..\\x',
                        'a/b/../../../copies2/x'], None)

    def test_absolute_names_drives_streams_and_devices_stay_inside_on_windows(self):
        for folder in ('C:\\case\\copies', '\\\\?\\C:\\case\\copies', '\\\\server\\share\\copies'):
            for name, expected in (
                    ('/Windows/x', 'Windows\\x'), ('\\\\server\\other\\x', 'server\\other\\x'),
                    ('C:x', 'C_x'), ('C:\\x', 'C_\\x'), ('D:/x', 'D_\\x'), ('a/D:x', 'a\\D_x'),
                    ('a/x.txt:hidden', 'a\\x.txt_hidden'), ('a/CON', 'a\\CON_'),
                    ('NUL.db', 'NUL_.db'), ('\\\\?\\C:\\x', '_\\C_\\x')):
                self.check(ntpath, folder, [name], expected)

    def test_an_ordinary_name_is_kept(self):
        self.check(posixpath, '/nowhere/case/copies', [TCC_MEMBER, '/' + TCC_MEMBER], TCC_MEMBER)
        self.check(ntpath, 'C:\\case\\copies', [TCC_MEMBER], TCC_MEMBER.replace('/', '\\'))

    def test_a_link_on_the_way_is_followed_before_the_comparison(self):
        with tempfile.TemporaryDirectory() as root:
            folder, other = os.path.join(root, 'copies'), os.path.join(root, 'other')
            os.mkdir(folder)
            os.mkdir(other)
            try:
                os.symlink(other, os.path.join(folder, 'link'), target_is_directory=True)
            except OSError:
                self.skipTest('links cannot be made here')
            self.assertIsNone(ilapfuncs.sysdiagnose_copy_path(folder, 'link/x'))
            self.assertEqual(ilapfuncs.sysdiagnose_copy_path(folder, 'plain/x'),
                             os.path.join(folder, 'plain', 'x'))


class _Case(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = os.path.realpath(temp.name)
        # Deep enough for the names used here to end inside self.root when they do climb.
        self.work = os.path.join(self.root, '1', '2', '3', '4', '5', '6', '7', 'work')
        self.evidence = os.path.join(self.root, 'evidence')
        os.makedirs(self.work)
        self.log = []

    def written(self):
        """Every file below the root that is not the evidence."""
        return sorted(os.path.relpath(os.path.join(folder, name), self.root)
                      for folder, _dirs, names in os.walk(self.root) for name in names
                      if not folder.startswith(self.evidence))

    def logged(self, text):
        return [line for line in self.log if text in line]


class TccTests(_Case):
    """The TCC.db copies of packed sysdiagnoses."""

    def run_tcc(self, archives):
        context = SimpleNamespace(
            get_files_found=lambda: archives, report_folder_base=self.work,
            get_relative_path=lambda path: str(path).replace(self.evidence, '').lstrip('/\\'))
        with mock.patch.object(tcc, 'logfunc', self.log.append):
            return tcc.tcc.__wrapped__(context)

    def test_a_name_that_climbs_out_is_refused_and_the_rest_is_read(self):
        good = _tcc_db(self.root, 'com.example.good')
        bad = _tcc_db(self.root, 'com.example.bad')
        names = [f'{SD}/{UP}landed/TCC.db', f'{SD} >> /{UP}landed/TCC.db']
        archive = _archive(self.evidence, [(name, bad) for name in names] + [(TCC_MEMBER, good)])
        _headers, rows, source = self.run_tcc([archive])
        self.assertEqual(self.written(), [])
        self.assertEqual([row[1] for row in rows], ['com.example.good'])
        self.assertEqual(source, f'{archive} >> {TCC_MEMBER}')
        for name in names:
            self.assertEqual(len(self.logged(repr(name))), 1, self.log)

    def test_the_folder_is_gone_and_nothing_else_is_after_the_run(self):
        archive = _archive(self.evidence, [(TCC_MEMBER, _tcc_db(self.root, 'com.example.good'))])
        self.run_tcc([archive])
        self.assertEqual(os.listdir(self.work), [])

    def test_two_archives_with_one_file_name_are_each_read(self):
        archives = [_archive(os.path.join(self.evidence, place),
                             [(TCC_MEMBER, _tcc_db(self.root, f'com.example.{place}'))])
                    for place in ('first', 'second')]
        rows = self.run_tcc(archives)[1]
        self.assertEqual([(row[1], row[5].replace('\\', '/').split('/')[0]) for row in rows],
                         [('com.example.first', 'first'), ('com.example.second', 'second')])

    def test_a_second_member_with_the_same_path_does_not_replace_the_first(self):
        archive = _archive(self.evidence, [
            (TCC_MEMBER, _tcc_db(self.root, 'com.example.first')),
            (f'/{TCC_MEMBER}', _tcc_db(self.root, 'com.example.second'))])
        rows = self.run_tcc([archive])[1]
        self.assertEqual([row[1] for row in rows], ['com.example.first'])
        self.assertEqual(len(self.logged('has the same path')), 1, self.log)


class LogarchiveTests(_Case):
    """The unified log files staged out of packed sysdiagnoses."""

    def staged(self, members):
        """What the reader is given: {path below the staged logarchive: bytes}."""
        archive = _archive(self.evidence, members)
        found = {}

        def reader(_binary, folder):
            for path in pathlib.Path(folder).rglob('*'):
                if path.is_file():
                    found[path.relative_to(folder).as_posix()] = path.read_bytes()
            return iter(())

        results = SimpleNamespace(set_source_path=lambda _path: None, extend=list)
        context = SimpleNamespace(get_files_found=lambda: [archive],
                                  get_data_folder=lambda: self.work,
                                  create_artifact_result=lambda **_kwargs: results)
        with mock.patch.object(logarchive, 'logfunc', self.log.append), \
                mock.patch.object(logarchive.unifiedlogs, 'find_iterator', return_value='reader'), \
                mock.patch.object(logarchive.unifiedlogs, 'iterator_version', return_value='reader 1'), \
                mock.patch.object(logarchive, 'rows_from_tracev3', reader):
            logarchive.logarchive.__wrapped__(context)
        return found

    def test_a_name_that_climbs_out_is_refused_and_the_rest_is_read(self):
        inner = f'{SD}/system_logs.logarchive'
        names = [f'{inner}/{UP}landed/one.txt', f'{SD}/db/diagnostics/{UP}landed/two.txt',
                 f'{SD}/db/uuidtext/{UP}landed/three.txt']
        found = self.staged([(name, b'x') for name in names]
                            + [(f'{inner}/Persist/0000000000000001.tracev3', b'log')])
        self.assertEqual(self.written(), [])
        self.assertEqual(found, {'Persist/0000000000000001.tracev3': b'log'})
        for name in names:
            self.assertEqual(len(self.logged(repr(name))), 1, self.log)

    def test_a_second_member_with_the_same_path_does_not_replace_the_first(self):
        found = self.staged([
            (f'{SD}/system_logs.logarchive/Persist/0000000000000001.tracev3', b'first'),
            (f'{SD}/again/system_logs.logarchive/Persist/0000000000000001.tracev3', b'second')])
        self.assertEqual(found, {'Persist/0000000000000001.tracev3': b'first'})
        self.assertEqual(len(self.logged('has the same path')), 1, self.log)

    def test_a_folder_that_cannot_be_made_does_not_end_the_copying(self):
        inner = f'{SD}/system_logs.logarchive'
        found = self.staged([(f'{inner}/Persist', b'a file'), (f'{inner}/Persist/x.tracev3', b'x'),
                             (f'{inner}/Special/0000000000000002.tracev3', b'log')])
        self.assertEqual(found, {'Persist': b'a file', 'Special/0000000000000002.tracev3': b'log'})


class ExportedFileNameTests(_Case):
    """Files an artifact names after a value of the database."""

    HOSTILE = ('a/../../x', 'b\\..\\..\\x', 'C:x', 'x:y')

    def assert_plain(self, name):
        for char in '/\\:':
            self.assertNotIn(char, name)

    def test_photo_exports_hold_no_separator(self):
        for value in self.HOSTILE:
            self.assert_plain(ph005._export_name(value, value))  # pylint: disable=protected-access
        self.assertEqual(ph005._export_name('IMG_0001.HEIC', 7), 'IMG_0001.HEIC-zPK7')  # pylint: disable=protected-access

    def test_the_contact_dictionaries_clean_the_stored_name(self):
        for module in ('Ph015PeopleandDetFacesNAD', 'Ph016AssetPeopleandDetFaces'):
            text = (REPO_ROOT / 'scripts' / 'artifacts' / f'{module}.py').read_text(encoding='utf-8')
            self.assertEqual(text.count("'zPerson-ContactMatchingDict_' + "), 10)
            self.assertEqual(text.count("'zPerson-ContactMatchingDict_' + sanitize_file_name(row["), 10)

    def test_the_cloudkit_export_stays_in_the_report_folder(self):
        for value in self.HOSTILE + (12,):
            cloudkitSharing.write_debug_bplist(self.work, 'zserversharedata', value, b'x')
        names = os.listdir(self.work)
        self.assertIn('zserversharedata_12.bplist', names)
        self.assertEqual(len(names), len(self.HOSTILE) + 1)
        for name in names:
            self.assert_plain(name)

    def test_the_translate_audio_name_is_cleaned(self):
        text = pathlib.Path(googleTranslate.__file__).read_text(encoding='utf-8')
        self.assertIn("audio_filename = sanitize_file_name(f'audio_{record[0]}", text)


if __name__ == '__main__':
    unittest.main()
