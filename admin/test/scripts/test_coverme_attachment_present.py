"""CoverMe attachment presence and stored fields, on synthetic stores with invented values."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.coverMe import coverme_ios_messages

_COLUMNS = (1, 2, 3, 4, 5, 6, 7, 8, 10, 20, 22, 23)


def _documents(root, container):
    folder = root / 'Containers/Data/Application' / container / 'Documents'
    (folder / 'uploadMedia').mkdir(parents=True)
    return folder


def _store(folder, attachments):
    '''A miliao.db with one sms row per (field10, field20) pair, newest first.'''
    path = folder / 'miliao.db'
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE sms (' + ', '.join(f'SMS_field{n}' for n in _COLUMNS) + ')')
    for index, (first, second) in enumerate(attachments):
        values = {1: index, 3: 'synthetic three', 4: 'synthetic four', 5: 1700000000 - index, 10: first, 20: second}
        db.execute(f'INSERT INTO sms VALUES ({",".join("?" * len(_COLUMNS))})',
                   [values.get(n) for n in _COLUMNS])
    db.commit()
    db.close()
    return path


def _run(root):
    files = [str(path) for path in sorted(root.rglob('*'))]
    headers, rows, _ = coverme_ios_messages.__wrapped__(
        SimpleNamespace(get_files_found=lambda: files))
    names = [header if isinstance(header, str) else header[0] for header in headers]
    return [dict(zip(names, row)) for row in rows]


class AttachmentPresentTests(unittest.TestCase):
    def test_present_is_blank_for_a_folder_that_is_not_gathered(self):
        with tempfile.TemporaryDirectory() as folder:
            documents = _documents(Path(folder), 'A')
            (documents / 'uploadMedia/here').write_bytes(b'12345')
            _store(documents, [('/Documents/uploadMedia/here', ''),
                               ('/Documents/uploadMedia/gone', ''),
                               ('/Documents/other/file', '/Documents/uploadMedia/here'),
                               (None, ''), ('', '')])
            rows = _run(Path(folder))
        self.assertEqual([(row['Attachment Present'], row['Attachment Bytes']) for row in rows],
                         [('Yes', '5'), ('No', ''), ('', ''), ('', ''), ('', '')])
        self.assertEqual(rows[2]['Attachment Path'], '/Documents/other/file')
        self.assertEqual(rows[2]['Second Attachment Path'], '/Documents/uploadMedia/here')

    def test_a_same_named_file_in_another_folder_is_not_the_attachment(self):
        with tempfile.TemporaryDirectory() as folder:
            documents = _documents(Path(folder), 'A')
            (documents / 'uploadMedia/same').write_bytes(b'12345')
            _store(documents, [('/Documents/other/same', ''), ('/Documents/uploadMedia/same', '')])
            rows = _run(Path(folder))
        self.assertEqual([(row['Attachment Present'], row['Attachment Bytes']) for row in rows],
                         [('', ''), ('Yes', '5')])

    def test_a_same_named_file_in_a_subfolder_is_not_the_attachment(self):
        with tempfile.TemporaryDirectory() as folder:
            documents = _documents(Path(folder), 'A')
            (documents / 'uploadMedia/sub').mkdir()
            (documents / 'uploadMedia/sub/same').write_bytes(b'12345')
            _store(documents, [('/Documents/uploadMedia/same', ''),
                               ('/Documents/uploadMedia/sub/same', '')])
            rows = _run(Path(folder))
        self.assertEqual([(row['Attachment Present'], row['Attachment Bytes']) for row in rows],
                         [('No', ''), ('Yes', '5')])

    def test_each_container_answers_for_its_own_files(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            _documents(root, 'A').joinpath('miliao.db').write_bytes(b'not a database')
            _store(_documents(root, 'B'), [('/Documents/uploadMedia/one', '')])
            third = _documents(root, 'C')
            (third / 'uploadMedia/one').write_bytes(b'123')
            _store(third, [('/Documents/uploadMedia/one', '')])
            rows = _run(root)
        self.assertEqual(sorted(row['Attachment Present'] for row in rows), ['No', 'Yes'])

    def test_field4_and_field3_are_reported_under_their_own_names(self):
        with tempfile.TemporaryDirectory() as folder:
            _store(_documents(Path(folder), 'A'), [(None, '')])
            rows = _run(Path(folder))
        self.assertEqual([(row['field4 (as stored)'], row['field3 (as stored)']) for row in rows],
                         [('synthetic four', 'synthetic three')])


if __name__ == '__main__':
    unittest.main()
