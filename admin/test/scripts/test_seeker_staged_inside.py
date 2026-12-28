"""Pin that a stored name cannot stage a file outside the data folder.

A tar member, or a file record of an iTunes backup, can hold a name with parent
steps ('../') or an absolute one. The name was joined to the data folder as it was, so the
file was written wherever it pointed. The empty, '.' and '..' parts are now left out, as the zip
seeker does. The recorded source path stays as stored.

The inputs are built here. Every expected value is written out as a literal.
"""
import hashlib
import io
import os
import pathlib
import plistlib
import shutil
import sqlite3
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import scripts.search_files as search_files  # pylint: disable=wrong-import-position


class TestStagedInside(unittest.TestCase):
    """Each input sits in a folder of its own, with the data folder two levels below it."""

    def setUp(self):
        self.root = os.path.realpath(tempfile.mkdtemp(prefix='leapp_staged_inside_'))
        self.addCleanup(shutil.rmtree, self.root, True)
        self.data = os.path.join(self.root, 'report', 'data')
        os.makedirs(self.data)
        patcher = mock.patch.object(search_files, 'logfunc', lambda *args, **kwargs: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _files(self):
        """Every probe file under the test's folder, relative to it, with its content."""
        found = {}
        for folder, _, names in os.walk(self.root):
            for name in names:
                if 'probe' in name:
                    path = os.path.join(folder, name)
                    with open(path, 'rb') as handle:
                        found[os.path.relpath(path, self.root).replace('\\', '/')] = handle.read()
        return found

    def _tar(self, *members):
        """A tar seeker over (name, content) members; content None makes a dangling link."""
        path = os.path.join(self.root, 'in.tar')
        with tarfile.open(path, 'w') as archive:
            for name, content in members:
                info = tarfile.TarInfo(name)
                if content is None:
                    info.type = tarfile.SYMTYPE
                    info.linkname = 'gone'
                    archive.addfile(info)
                else:
                    info.size = len(content)
                    archive.addfile(info, io.BytesIO(content))
        seeker = search_files.FileSeekerTar(path, self.data)
        self.addCleanup(seeker.cleanup)
        return seeker

    def test_tar_ordinary_names_are_unchanged(self):
        self._tar(('./private//var/probe.txt', b'one'), ('a..b/probe..txt', b'two')).search('*probe*')
        self.assertEqual(self._files(), {'report/data/private/var/probe.txt': b'one',
                                         'report/data/a..b/probe..txt': b'two'})

    def test_tar_parent_steps(self):
        seeker = self._tar(('../../probe.txt', b'one'), ('a/../../../probe2.txt', b'two'))
        paths = seeker.search('*probe*')
        self.assertEqual(self._files(), {'report/data/probe.txt': b'one',
                                         'report/data/a/probe2.txt': b'two'})
        self.assertEqual([seeker.file_infos[path].source_path for path in paths],
                         ['../../probe.txt', 'a/../../../probe2.txt'])

    def test_tar_absolute_name(self):
        outside = os.path.join(self.root, 'outside').replace('\\', '/')
        self._tar((outside + '/probe.txt', b'one')).search('*probe*')
        self.assertFalse(os.path.exists(outside))
        self.assertEqual(list(self._files().values()), [b'one'])

    def test_tar_name_that_lands_on_another_member(self):
        self._tar(('probe.txt', b'one'), ('../../probe.txt', b'two')).search('*probe*')
        files = self._files()
        self.assertEqual(sorted(files.values()), [b'one', b'two'])
        self.assertEqual(files['report/data/probe.txt'], b'one')
        self.assertTrue(all(name.startswith('report/data/') for name in files))

    def test_tar_repeated_name(self):
        self._tar(('../../probe.txt', b'one'), ('../../probe.txt', b'two')).search('*probe*')
        files = self._files()
        self.assertEqual(sorted(files.values()), [b'one', b'two'])
        self.assertTrue(all(name.startswith('report/data/') for name in files))

    def test_tar_name_with_no_part_left(self):
        self._tar(('..', b'one'), ('..', b'two'), ('.', b'three'), ('../..', None)).search('*')
        self.assertEqual(sorted(os.listdir(os.path.dirname(self.data))), ['data'])
        contents = []
        for name in os.listdir(self.data):
            with open(os.path.join(self.data, name), 'rb') as handle:
                contents.append(handle.read())
        self.assertEqual(sorted(contents), [b'one', b'three', b'two'])

    def test_tar_root_folder_adds_nothing(self):
        path = os.path.join(self.root, 'rooted.tar')
        with tarfile.open(path, 'w') as archive:
            info = tarfile.TarInfo('./')
            info.type = tarfile.DIRTYPE
            archive.addfile(info)
        seeker = search_files.FileSeekerTar(path, self.data)
        self.addCleanup(seeker.cleanup)
        self.assertEqual(seeker.search('*'), [self.data])
        self.assertEqual(os.listdir(self.data), [])

    def test_tar_folder_and_dangling_link(self):
        path = os.path.join(self.root, 'folder.tar')
        with tarfile.open(path, 'w') as archive:
            info = tarfile.TarInfo('../../probe_folder')
            info.type = tarfile.DIRTYPE
            archive.addfile(info)
        seeker = search_files.FileSeekerTar(path, self.data)
        self.addCleanup(seeker.cleanup)
        seeker.search('*probe*')
        self.assertFalse(os.path.exists(os.path.join(self.root, 'probe_folder')))
        self.assertTrue(os.path.isdir(os.path.join(self.data, 'probe_folder')))
        self.assertEqual(self._tar(('../../probe_link', None)).search('*probe*'),
                         [os.path.join(self.data, 'probe_link')])

    def test_windows_separators(self):
        with mock.patch.object(search_files.os, 'sep', '\\'):
            staged = search_files._path_inside('data', '..\\..\\a/..\\probe.txt')  # pylint: disable=protected-access
        self.assertEqual(staged, os.path.join('data', 'a', 'probe.txt'))

    @unittest.skipUnless(hasattr(search_files, 'FileSeekerItunes'), 'no iTunes backup seeker here')
    def test_itunes_backup(self):
        outside = os.path.join(self.root, 'outside').replace('\\', '/')
        backup = os.path.join(self.root, 'backup')
        record = plistlib.dumps({'$archiver': 'NSKeyedArchiver', '$version': 100000,
                                 '$top': {'root': plistlib.UID(1)},
                                 '$objects': ['$null', {'Birth': 1, 'LastModified': 1, 'Size': 3}]},
                                fmt=plistlib.FMT_BINARY)  # pylint: disable=no-member
        os.makedirs(backup)
        database = sqlite3.connect(os.path.join(backup, 'Manifest.db'))
        database.execute('CREATE TABLE Files (fileID TEXT, domain TEXT, relativePath TEXT, '
                         'flags INTEGER, file BLOB)')
        for name, content in (('Library/probe.txt', b'one'), (outside + '/probe.txt', b'two'),
                              ('../' * 5 + 'probe.txt', b'six')):
            file_id = hashlib.sha1(name.encode()).hexdigest()
            os.makedirs(os.path.join(backup, file_id[:2]), exist_ok=True)
            with open(os.path.join(backup, file_id[:2], file_id), 'wb') as handle:
                handle.write(content)
            database.execute('INSERT INTO Files VALUES (?, ?, ?, 1, ?)',
                             (file_id, 'HomeDomain', name, record))
        database.commit()
        database.close()
        search_files.FileSeekerItunes(backup, self.data, 'db', None).search('*probe*')  # pylint: disable=no-member
        files = self._files()
        self.assertEqual(sorted(files.values()), [b'one', b'six', b'two'])
        self.assertEqual(files['report/data/private/var/mobile/Library/probe.txt'], b'one')
        self.assertTrue(all(name.startswith('report/data/') for name in files))


if __name__ == '__main__':
    unittest.main()
