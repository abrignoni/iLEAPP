"""Hikvision media comes only from the app folder that holds database.hik."""

from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from scripts.artifacts import hikvision
from scripts.context import Context
from scripts.search_files import FileSeekerDir, FileSeekerItunes, FileSeekerZip

APPS = 'private/var/mobile/Containers/Data/Application'
MEDIA = ('2024/01/02/one.jpg', '2024/01/03/two.mov', '2024/01/03/three.mp4')
NOT_DATED = ('2024/01/02/more/four.jpg', 'albums/01/02/five.jpg', 'inner/Documents/2024/01/02/six.jpg')


class TestHikvisionMediaScope(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(Context.clear)
        self.root = Path(folder.name)

    def _run(self, seeker, data_folder):
        found = [path for pattern in hikvision.__artifacts_v2__['hikvisionMedia']['paths']
                 for path in seeker.search(pattern)]
        Context.clear()
        Context.set_seeker(seeker)
        Context.set_files_found(found)
        with patch.object(Context, 'get_relative_path',
                          staticmethod(lambda path: str(Path(path).relative_to(data_folder)))), \
                patch.object(hikvision, 'check_in_media', side_effect=lambda path, name: name):
            _headers, rows, _sources = hikvision.hikvisionMedia.__wrapped__(Context)
        staged = {path.relative_to(data_folder).as_posix() for path in data_folder.rglob('*') if path.is_file()}
        return {Path(row[0]).as_posix() for row in rows}, len(rows), staged

    def _tree(self, first, second, other):
        files = {f'{first}/Documents/{name}': b'x' for name in ('database.hik', 'database.hik-wal', *MEDIA, *NOT_DATED)}
        files.update({f'{second}/Documents/{name}': b'x' for name in ('database.hik', MEDIA[0])})
        files.update({f'{other}/Documents/{name}': b'x' for name in ('Messages.db', *MEDIA)})
        expected = {f'{first}/Documents/{name}' for name in MEDIA} | {f'{second}/Documents/{MEDIA[0]}'}
        return files, expected

    def _check(self, seeker, data_folder, expected, other):
        rows, count, staged = self._run(seeker, data_folder)
        self.assertEqual(rows, expected)
        self.assertEqual(count, len(expected))
        self.assertFalse([path for path in staged if path.startswith(other)], 'another app was copied')

    def test_folder_and_zip(self):
        other = f'{APPS}/CCC'
        files, expected = self._tree(f'{APPS}/AAA', f'{APPS}/BBB [1]', other)
        source = self.root / 'source'
        with zipfile.ZipFile(self.root / 'source.zip', 'w') as archive:
            for name, content in files.items():
                (source / name).parent.mkdir(parents=True, exist_ok=True)
                (source / name).write_bytes(content)
                archive.writestr(name, content)
        for kind, seeker_type, path in (('fs', FileSeekerDir, source), ('zip', FileSeekerZip, self.root / 'source.zip')):
            with self.subTest(kind), patch('scripts.search_files.logfunc'):
                data_folder = self.root / kind
                data_folder.mkdir()
                seeker = seeker_type(str(path), str(data_folder))
                self._check(seeker, data_folder, expected, other)
                seeker.cleanup()

    def test_itunes_backup(self):
        backup = self.root / 'backup'
        backup.mkdir()
        database = sqlite3.connect(backup / 'Manifest.db')
        database.execute('CREATE TABLE Files (fileID TEXT, domain TEXT, relativePath TEXT, flags INTEGER, file BLOB)')
        files, _expected = self._tree('AppDomain-app.one', 'AppDomain-app.two', 'AppDomain-app.other')
        for number, (name, content) in enumerate(files.items()):
            domain, _, relative = name.partition('/')
            file_id = f'{number:040x}'
            (backup / file_id[:2]).mkdir(exist_ok=True)
            (backup / file_id[:2] / file_id).write_bytes(content)
            database.execute('INSERT INTO Files VALUES (?, ?, ?, 1, NULL)', (file_id, domain, relative))
        database.commit()
        database.close()
        data_folder = self.root / 'data'
        data_folder.mkdir()
        with patch('scripts.search_files.logfunc'):
            seeker = FileSeekerItunes(str(backup), str(data_folder), 'db', None)
            names = {domain: seeker.get_root_path_from_domain(f'AppDomain-{domain}').lstrip('/')
                     for domain in ('app.one', 'app.two', 'app.other')}
            expected = {f'{names["app.one"]}/Documents/{name}' for name in MEDIA}
            expected.add(f'{names["app.two"]}/Documents/{MEDIA[0]}')
            self._check(seeker, data_folder, expected, names['app.other'])


if __name__ == '__main__':
    unittest.main()
