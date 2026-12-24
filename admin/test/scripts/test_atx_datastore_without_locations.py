"""atxDatastore must report the alog rows, with their app, when another table cannot be read.

The alog table on the iOS 12.4 image ctf2020_ios12 has no geohash or coarseGeohash column, and
Local.sqlite can be missing or not a database. The query named the first two and joined the second, so either one
lost every row. The app names are a third table, alogBundleId. All data here is synthetic.
"""
import datetime
import pathlib
import sqlite3
import sys
import tempfile
import types
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import atxDatastore  # pylint: disable=wrong-import-position

PLACE = bytes(range(16))
OTHER_PLACE = bytes(range(16, 32))
START = datetime.datetime(2020, 1, 1, tzinfo=datetime.timezone.utc)
START_COCOA = 599529600


def _make_atx(folder):
    path = folder / '_ATXDataStore.db'
    db = sqlite3.connect(path)
    db.executescript('''
        CREATE TABLE alogAction (id INTEGER PRIMARY KEY, actionType TEXT);
        CREATE TABLE alog (id INTEGER PRIMARY KEY, bundleId INT, actionType INT, date INT,
            location BLOB, prevLocation BLOB, appSessionStartDate INT, appSessionEndDate INT);
        CREATE TABLE alogBundleId (id INTEGER PRIMARY KEY, bundleId TEXT UNIQUE NOT NULL);
        INSERT INTO alogAction VALUES (7, 'SyntheticIntent');
        INSERT INTO alogBundleId VALUES (3, 'com.example.synthetic');
    ''')
    db.executemany('INSERT INTO alog VALUES (?, ?, 7, ?, ?, ?, ?, NULL)', [
        (1, 3, START_COCOA, PLACE, OTHER_PLACE, START_COCOA),
        (2, 4, START_COCOA, None, None, None),
    ])
    db.commit()
    db.close()
    return str(path)


def _make_local(folder):
    path = folder / 'Local.sqlite'
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTMO '
               '(ZIDENTIFIER BLOB, ZLOCATIONLATITUDE REAL, ZLOCATIONLONGITUDE REAL)')
    db.execute('INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTMO VALUES (?, 1.5, 2.5)', (PLACE,))
    db.commit()
    db.close()
    return str(path)


def _run(files):
    context = types.SimpleNamespace(get_files_found=lambda: files)
    _, rows, source = atxDatastore.atx_datastore.__wrapped__(context)
    return rows, source


class AtxDatastoreWithoutLocations(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        self.atx = _make_atx(self.folder)

    def expected(self, latitude, longitude, bundle_id='com.example.synthetic'):
        """Row 2 names an app number that alogBundleId does not hold."""
        return [
            (START, START, '', bundle_id, 'SyntheticIntent', latitude, longitude, PLACE.hex().upper(),
             OTHER_PLACE.hex().upper(), 1),
            (START, '', '', '', 'SyntheticIntent', None, None, '', '', 2),
        ]

    def test_alog_without_geohash_columns(self):
        local = _make_local(self.folder)
        rows, source = _run([self.atx, local])
        self.assertEqual(rows, self.expected(1.5, 2.5))
        self.assertEqual(source, f'{self.atx}\n{local}')

    def test_local_sqlite_is_not_a_database(self):
        local = self.folder / 'Local.sqlite'
        local.write_bytes(b'\x07' + bytes(7))
        rows, source = _run([self.atx, str(local)])
        self.assertEqual(rows, self.expected(None, None))
        self.assertEqual(source, self.atx)

    def test_learned_locations_page_is_damaged(self):
        local = pathlib.Path(_make_local(self.folder))
        data = bytearray(local.read_bytes())
        page = int.from_bytes(data[16:18], 'big')
        data[page:page + 64] = b'\xff' * 64  # the table's own page; the schema page stays readable
        local.write_bytes(data)
        self.assertTrue(atxDatastore.does_table_exist_in_db(
            str(local), 'ZRTLEARNEDLOCATIONOFINTERESTMO'))
        rows, _ = _run([self.atx, str(local)])
        self.assertEqual(rows, self.expected(None, None))

    def test_one_damaged_page_keeps_the_places_already_read(self):
        local = self.folder / 'Local.sqlite'
        db = sqlite3.connect(local)
        db.execute('CREATE TABLE ZRTLEARNEDLOCATIONOFINTERESTMO '
                   '(ZIDENTIFIER BLOB, ZLOCATIONLATITUDE REAL, ZLOCATIONLONGITUDE REAL)')
        db.execute('INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTMO VALUES (?, 1.5, 2.5)', (PLACE,))
        db.executemany('INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTMO VALUES (?, 0, 0)',
                       [(number.to_bytes(16, 'big'),) for number in range(1000, 2000)])
        db.commit()
        page = db.execute('PRAGMA page_size').fetchone()[0]
        db.close()
        data = bytearray(local.read_bytes())
        data[-page:] = b'\xff' * page
        local.write_bytes(data)
        rows, _ = _run([self.atx, str(local)])
        self.assertEqual(rows, self.expected(1.5, 2.5))

    def test_two_places_with_one_identifier_give_two_rows(self):
        local = _make_local(self.folder)
        db = sqlite3.connect(local)
        db.execute('INSERT INTO ZRTLEARNEDLOCATIONOFINTERESTMO VALUES (?, 3.5, 4.5)', (PLACE,))
        db.commit()
        db.close()
        rows, _ = _run([self.atx, local])
        self.assertEqual([row[5:7] for row in rows], [(1.5, 2.5), (3.5, 4.5), (None, None)])

    def test_local_sqlite_is_missing(self):
        rows, source = _run([self.atx])
        self.assertEqual(rows, self.expected(None, None))
        self.assertEqual(source, self.atx)

    def test_missing_app_table_costs_the_name_and_not_the_row(self):
        db = sqlite3.connect(self.atx)
        db.execute('DROP TABLE alogBundleId')
        db.commit()
        db.close()
        rows, _ = _run([self.atx])
        self.assertEqual(rows, self.expected(None, None, ''))

    def test_damaged_app_table_costs_the_name_and_not_the_row(self):
        db = sqlite3.connect(self.atx)
        page_size = db.execute('PRAGMA page_size').fetchone()[0]
        page = db.execute("SELECT rootpage FROM sqlite_master WHERE name = 'alogBundleId'").fetchone()[0]
        db.close()
        data = bytearray(pathlib.Path(self.atx).read_bytes())
        data[(page - 1) * page_size:page * page_size] = b'\xff' * page_size
        pathlib.Path(self.atx).write_bytes(data)
        rows, _ = _run([self.atx])
        self.assertEqual(rows, self.expected(None, None, ''))

    def test_bundle_id_header(self):
        context = types.SimpleNamespace(get_files_found=lambda: [self.atx])
        headers, rows, _ = atxDatastore.atx_datastore.__wrapped__(context)
        self.assertEqual(rows[0][headers.index('Bundle ID')], 'com.example.synthetic')


if __name__ == '__main__':
    unittest.main()
