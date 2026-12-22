"""photosAssetChanges reads Asset changes from the Core Data persistent history of synthetic Photos.sqlite stores."""
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
import fnmatch
import sqlite3
import tempfile
import unittest

from scripts.artifacts import photosAssetChanges as parser

MAIN = 'private/var/mobile/Media/PhotoData/Photos.sqlite'
SYNDICATION = ('private/var/mobile/Library/Photos/Libraries/Syndication.photoslibrary/'
               'database/Photos.sqlite')
PLAYGROUND = ('private/var/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/'
              '00000000-0000-0000-0000-000000000001.photoslibrary/database/Photos.sqlite')

SCHEMA = (
    'CREATE TABLE ATRANSACTION (Z_PK INTEGER PRIMARY KEY, ZCONTEXTNAMETS INTEGER, ZTIMESTAMP FLOAT)',
    'CREATE TABLE ACHANGE (Z_PK INTEGER PRIMARY KEY, ZCHANGETYPE INTEGER, ZENTITY INTEGER, '
    'ZENTITYPK INTEGER, ZTRANSACTIONID INTEGER, ZTOMBSTONE0 BLOB, ZTOMBSTONE1 BLOB, ZTOMBSTONE2 BLOB, '
    'ZTOMBSTONE3 BLOB, ZTOMBSTONE4 BLOB, ZTOMBSTONE5 BLOB)',
    'CREATE TABLE ATRANSACTIONSTRING (Z_PK INTEGER PRIMARY KEY, ZNAME VARCHAR)',
    'CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR)',
    'CREATE TABLE ZASSET (Z_PK INTEGER PRIMARY KEY, ZFILENAME VARCHAR, ZDIRECTORY VARCHAR, ZUUID VARCHAR)',
    'CREATE TABLE ZADDITIONALASSETATTRIBUTES (Z_PK INTEGER PRIMARY KEY, ZASSET INTEGER, '
    'ZORIGINALFILENAME VARCHAR)',
)

STRINGS = [(1, 'PhotoKit changes: com.example.client (Client) (fs=1/file=2)'),
           (2, 'background worker (fs=1/file=2)')]
UUID = '00000000-1111-2222-3333-444444444444'
ENTITIES = [(3, 'Asset'), (7, 'Album')]
ASSETS = ((10, 'IMG_0001.HEIC', 'DCIM/100TEST', 'UUID-10'), (11, 'IMG_0002.PNG', 'DCIM/100TEST', 'UUID-11'))
ATTRIBUTES = [(1, 10, 'original-10.HEIC'), (2, 11, 'original-11.PNG')]


class TestPhotosAssetChanges(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # An examiner's folder that looks like evidence must not decide the Library column.
        self.root = Path(directory.name) / 'Syndication.photoslibrary' / 'data'

    def store(self, evidence_path, transactions=(), changes=(), assets=ASSETS):
        path = self.root / evidence_path
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for statement in SCHEMA:
            db.execute(statement)
        db.executemany('INSERT INTO ATRANSACTIONSTRING VALUES (?, ?)', STRINGS)
        db.executemany('INSERT INTO Z_PRIMARYKEY VALUES (?, ?)', ENTITIES)
        db.executemany('INSERT INTO ZASSET VALUES (?, ?, ?, ?)', assets)
        db.executemany('INSERT INTO ZADDITIONALASSETATTRIBUTES VALUES (?, ?, ?)', ATTRIBUTES)
        db.executemany('INSERT INTO ATRANSACTION (Z_PK, ZTIMESTAMP, ZCONTEXTNAMETS) VALUES (?, ?, ?)',
                       transactions)
        for change in changes:
            columns = ('ZTRANSACTIONID', 'ZCHANGETYPE', 'ZENTITY', 'ZENTITYPK',
                       *[f'ZTOMBSTONE{position}' for position in range(len(change) - 4)])
            db.execute(f'INSERT INTO ACHANGE ({", ".join(columns)}) VALUES ({", ".join("?" * len(change))})',
                       change)
        db.commit()
        db.close()
        return str(path)

    def execute(self, path, statement):
        db = sqlite3.connect(path)
        db.execute(statement)
        db.commit()
        db.close()

    def run_parser(self, *files):
        context = SimpleNamespace(
            get_files_found=lambda: list(files),
            get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, source = parser.photosAssetChanges.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows], source

    def test_insert_row_with_asset_details(self):
        path = self.store(MAIN, [(1, 600000000.0, 1)], [(1, 0, 3, 10)])
        rows, source = self.run_parser(path)
        self.assertEqual(rows, [{
            'Timestamp': datetime(2020, 1, 6, 10, 40, tzinfo=timezone.utc),
            'Library': 'Main',
            'Change Type': 'Insert',
            'Asset Row ID': 10,
            'File Name': 'IMG_0001.HEIC',
            'Directory': 'DCIM/100TEST',
            'Original File Name': 'original-10.HEIC',
            'Asset UUID': 'UUID-10',
            'Client in Context Name': 'com.example.client',
            'Context Name (as stored)': STRINGS[0][1],
            'Transaction Row': 1,
            'Change Row': 1,
            'Tombstone Values (as stored)': '',
            'Trashed Date': '',
            'Deletion Reason (as stored)': '',
        }])
        self.assertEqual(source, path)

    def test_image_playground_library_is_matched_and_named(self):
        patterns = parser.__artifacts_v2__['photosAssetChanges']['paths']
        self.assertTrue(any(fnmatch.fnmatchcase('x/' + PLAYGROUND, pattern) for pattern in patterns))
        paths = [self.store(path, [(1, 1.0, 1)], [(1, 0, 3, 10)])
                 for path in (MAIN, SYNDICATION, PLAYGROUND, 'copy/Syndication.photoslibrary/' + MAIN)]
        rows, source = self.run_parser(*paths)
        self.assertEqual(sorted(row['Library'] for row in rows),
                         ['GenerativePlayground', 'Main', 'Main', 'Syndication'])
        self.assertEqual(set(source.split('\n')), set(paths))

    def test_change_types_labelled_and_updates_left_out(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 2)], [
            (1, 0, 3, 10), (1, 1, 3, 10), (1, 2, 3, 12), (1, 9, 3, 10)]))
        self.assertEqual([row['Change Type'] for row in rows], ['Insert', 'Delete', 9])
        self.assertEqual(rows[0]['Client in Context Name'], '')

    def test_only_asset_entity(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 2)], [
            (1, 0, 7, 10), (1, 0, 3, 11), (1, 0, 55, 10)]))
        self.assertEqual([(row['Change Row'], row['Asset Row ID']) for row in rows], [(2, 11)])

    def test_deleted_asset_kept_with_blank_details(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 2)], [(1, 2, 3, 99)]))
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['Change Type'], rows[0]['Asset Row ID']), ('Delete', 99))
        for name in ('File Name', 'Directory', 'Original File Name', 'Asset UUID'):
            self.assertEqual(rows[0][name], '', name)

    def test_tombstone_text_number_and_binary(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 2)], [
            (1, 2, 3, 99, 'UUID-99', None, 42, b'\x01\xab', '', None)]))
        self.assertEqual(rows[0]['Tombstone Values (as stored)'], '0: UUID-99, 2: 42, 3: 01ab')

    def test_delete_reports_what_the_model_kept(self):
        layouts = (('GUID', 1, UUID), ('GUID', 1, 'reason', UUID),
                   ('GUID', 1, 'reason', 600000000.0, 1, UUID), ('GUID', 1, 'reason', 0, 600000000.0, 1, UUID),
                   (None, 0, None, None, None, UUID))
        path = self.store(MAIN, [(1, 1.0, 2)])
        self.execute(path, 'ALTER TABLE ACHANGE ADD COLUMN ZTOMBSTONE6 BLOB')
        db = sqlite3.connect(path)
        for layout in layouts:
            db.execute(f'INSERT INTO ACHANGE (ZTRANSACTIONID, ZCHANGETYPE, ZENTITY, ZENTITYPK, '
                       f'{", ".join(f"ZTOMBSTONE{n}" for n in range(len(layout)))}) '
                       f'VALUES (1, 2, 3, 99, {", ".join("?" * len(layout))})', layout)
        db.commit()
        db.close()
        rows, _ = self.run_parser(path)
        trashed = datetime(2020, 1, 6, 10, 40, tzinfo=timezone.utc)
        self.assertEqual([row['Asset UUID'] for row in rows], [UUID] * 5)
        self.assertEqual([(row['Deletion Reason (as stored)'], row['Trashed Date']) for row in rows],
                         [('', ''), ('reason', ''), ('reason', trashed), ('reason', trashed), ('', '')])

    def test_unknown_tombstone_layout_is_not_named(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 2)], [(1, 2, 3, 99, 'a', 1, 'b', 2.0, UUID)]))
        self.assertEqual((rows[0]['Asset UUID'], rows[0]['Deletion Reason (as stored)'], rows[0]['Trashed Date']),
                         ('', '', ''))
        self.assertIn(UUID, rows[0]['Tombstone Values (as stored)'])

    def test_many_changes_of_one_asset(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 2), (2, 2.0, 2)], [
            (1, 0, 3, 10), (1, 0, 3, 11), (2, 2, 3, 10), (2, 1, 3, 10)]))
        self.assertEqual([(row['Asset Row ID'], row['File Name']) for row in rows],
                         [(10, 'IMG_0001.HEIC'), (11, 'IMG_0002.PNG'), (10, 'IMG_0001.HEIC')])

    def test_both_libraries_in_time_order(self):
        main = self.store(MAIN, [(1, 30.0, 2), (2, 10.0, 2)], [(1, 0, 3, 10), (2, 0, 3, 10)])
        syndication = self.store(SYNDICATION, [(1, 20.0, 2)], [(1, 0, 3, 11)])
        rows, source = self.run_parser(syndication, syndication + '-wal', main, main + '-shm')
        self.assertEqual([(row['Library'], row['Change Row']) for row in rows],
                         [('Main', 2), ('Syndication', 1), ('Main', 1)])
        self.assertEqual(source.split('\n'), [main, syndication])

    def test_missing_time_stays_blank(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, None, 2)], [(1, 0, 3, 10)]))
        self.assertEqual(rows[0]['Timestamp'], '')

    def test_change_without_transaction(self):
        rows, _ = self.run_parser(self.store(MAIN, [], [(5, 0, 3, 10)]))
        self.assertEqual((rows[0]['Timestamp'], rows[0]['Context Name (as stored)'], rows[0]['Transaction Row']),
                         ('', '', 5))

    def test_store_without_history_or_asset_entity(self):
        self.assertEqual(self.run_parser(self.store(MAIN))[0], [])
        no_entity = self.store(SYNDICATION, [(1, 1.0, 2)], [(1, 0, 3, 10)])
        self.execute(no_entity, "DELETE FROM Z_PRIMARYKEY WHERE Z_NAME = 'Asset'")
        self.assertEqual(self.run_parser(no_entity)[0], [])
        self.execute(no_entity, 'DROP TABLE ACHANGE')
        self.assertEqual(self.run_parser(no_entity)[0], [])
        self.assertEqual(self.run_parser(), ([], ''))

    def test_without_asset_tables(self):
        path = self.store(MAIN, [(1, 1.0, 2)], [(1, 0, 3, 10)])
        self.execute(path, 'DROP TABLE ZADDITIONALASSETATTRIBUTES')
        rows, _ = self.run_parser(path)
        self.assertEqual((rows[0]['File Name'], rows[0]['Original File Name']), ('IMG_0001.HEIC', ''))
        self.execute(path, 'DROP TABLE ZASSET')
        rows, _ = self.run_parser(path)
        self.assertEqual((rows[0]['Change Type'], rows[0]['File Name']), ('Insert', ''))

    def test_absent_tombstone_columns_read_as_blank(self):
        path = self.store(MAIN, [(1, 1.0, 2)], [(1, 2, 3, 99, 'kept')])
        self.execute(path, 'ALTER TABLE ACHANGE DROP COLUMN ZTOMBSTONE5')
        self.execute(path, 'ALTER TABLE ACHANGE DROP COLUMN ZTOMBSTONE4')
        rows, _ = self.run_parser(path)
        self.assertEqual(rows[0]['Tombstone Values (as stored)'], '0: kept')


if __name__ == '__main__':
    unittest.main()
