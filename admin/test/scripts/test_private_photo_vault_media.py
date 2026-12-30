"""Private Photo Vault media and trespass columns, on synthetic stores with invented values."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.privatePhotoVault import photo_vault_ios_break_in_attempts, photo_vault_ios_media

_MEDIA = ('ZCREATIONDATE', 'ZLASTMODIFICATIONDATE', 'ZTRASHEDDATE', 'ZFILETYPE', 'ZLARGEFILE', 'ZMEDIUMFILE',
          'ZTHUMBFILE', 'ZALBUM', 'ZISENCRYPTED', 'ZISDOWNLOADED', 'ZISTHUMBDOWNLOADED', 'ZUPLOADED',
          'ZDIDDELETE', 'ZUDID')
_TRESPASS = ('ZDATE', 'ZLOGINTYPE', 'ZDEVICENAME', 'ZLATITUDE', 'ZLONGITUDE', 'ZFILENAME', 'ZTHUMBFILENAME',
             'ZISENCRYPTED', 'ZSYNCID', 'ZUDID')


def _run(function, albums=(), album_columns=('Z_PK', 'ZTITLE', 'ZISDECOY')):
    """Rows for a store with one item per album key 1 to 4 and one trespass record."""
    with tempfile.TemporaryDirectory() as folder:
        container = Path(folder) / 'Containers/Data/Application/AAAA'
        store = container / 'Library/Application Support/PPVCoreData.sqlite'
        picture = container / 'Library/PPV_Pics/large-1'
        for path in (store, picture):
            path.parent.mkdir(parents=True)
        picture.write_bytes(b'12345')
        db = sqlite3.connect(store)
        for table, columns in (('ZALBUM', album_columns), ('ZMEDIAITEM', _MEDIA), ('ZTRESSPASSRECORD', _TRESPASS)):
            db.execute(f'CREATE TABLE {table} ({", ".join(columns)})')
        db.executemany(f'INSERT INTO ZALBUM VALUES ({", ".join("?" * len(album_columns))})', albums)
        # The rows come newest first, so album 1 gets the latest date.
        db.executemany('INSERT INTO ZMEDIAITEM (ZCREATIONDATE, ZLARGEFILE, ZALBUM) VALUES (?, ?, ?)',
                       [(1000 - key, f'large-{key}', key) for key in range(1, 5)])
        db.execute("INSERT INTO ZTRESSPASSRECORD (ZDATE, ZFILENAME) VALUES (1000, 'synthetic-name')")
        db.commit()
        db.close()
        files = [str(store), str(picture)]
        headers, rows, _ = function.__wrapped__(SimpleNamespace(get_files_found=lambda: files))
    names = [header if isinstance(header, str) else header[0] for header in headers]
    return [dict(zip(names, row, strict=True)) for row in rows]


class MediaRows(unittest.TestCase):
    def test_the_flag_tells_two_albums_with_one_title_apart(self):
        rows = _run(photo_vault_ios_media, [(1, 'Same', 0), (2, 'Same', 1), (3, 'Same', None)])
        self.assertEqual([(row['Album'], row['Decoy Album']) for row in rows],
                         [('Same', 'No'), ('Same', 'Yes'), ('Same', ''), ('', '')])

    def test_a_store_without_the_flag_keeps_its_album_titles(self):
        rows = _run(photo_vault_ios_media, [(1, 'One'), (2, 'Two')], ('Z_PK', 'ZTITLE'))
        self.assertEqual([(row['Album'], row['Decoy Album']) for row in rows],
                         [('One', ''), ('Two', ''), ('', ''), ('', '')])

    def test_the_large_file_columns_describe_zlargefile(self):
        rows = _run(photo_vault_ios_media)
        self.assertEqual([(row['Large File'], row['Large File Present'], row['Large File Bytes']) for row in rows[:2]],
                         [('large-1', 'Yes', '5'), ('large-2', 'No', '')])


class TrespassRows(unittest.TestCase):
    def test_the_file_name_is_reported_under_its_own_name(self):
        self.assertEqual([row['File Name'] for row in _run(photo_vault_ios_break_in_attempts)], ['synthetic-name'])


if __name__ == '__main__':
    unittest.main()
