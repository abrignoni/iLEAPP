"""photosChangeHistory reads Core Data persistent history from synthetic Photos.sqlite stores."""
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
import fnmatch
import sqlite3
import tempfile
import unittest

from scripts.artifacts import photosChangeHistory as parser

MAIN = 'private/var/mobile/Media/PhotoData/Photos.sqlite'
SYNDICATION = ('private/var/mobile/Library/Photos/Libraries/Syndication.photoslibrary/'
               'database/Photos.sqlite')
PLAYGROUND = ('private/var/mobile/Library/Photos/Libraries/Application/com.apple.GenerativePlayground/'
              '00000000-0000-0000-0000-000000000001.photoslibrary/database/Photos.sqlite')

SCHEMA = (
    'CREATE TABLE ATRANSACTION (Z_PK INTEGER PRIMARY KEY, ZBUNDLEIDTS INTEGER, '
    'ZCONTEXTNAMETS INTEGER, ZPROCESSIDTS INTEGER, ZTIMESTAMP FLOAT)',
    'CREATE TABLE ACHANGE (Z_PK INTEGER PRIMARY KEY, ZCHANGETYPE INTEGER, ZENTITY INTEGER, '
    'ZENTITYPK INTEGER, ZTRANSACTIONID INTEGER)',
    'CREATE TABLE ATRANSACTIONSTRING (Z_PK INTEGER PRIMARY KEY, ZNAME VARCHAR)',
    'CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR)',
)

STRINGS = [(1, 'com.example.daemon'), (2, 'daemon'),
           (3, 'PhotoKit changes: com.example.client (Client) (fs=1/file=2)'),
           (4, 'background worker (fs=1/file=2)')]
ENTITIES = [(3, 'Asset'), (7, 'Album')]
BLANKED = ('Inserts', 'Updates', 'Deletes', 'Inserted Entities', 'Updated Entities', 'Deleted Entities')


class TestPhotosChangeHistory(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        # An examiner's folder that looks like evidence must not decide the Library column.
        self.root = Path(directory.name) / 'Syndication.photoslibrary' / 'data'

    def store(self, evidence_path, transactions=(), changes=()):
        path = self.root / evidence_path
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for statement in SCHEMA:
            db.execute(statement)
        db.executemany('INSERT INTO ATRANSACTIONSTRING VALUES (?, ?)', STRINGS)
        db.executemany('INSERT INTO Z_PRIMARYKEY VALUES (?, ?)', ENTITIES)
        db.executemany('INSERT INTO ATRANSACTION (Z_PK, ZTIMESTAMP, ZCONTEXTNAMETS, ZBUNDLEIDTS, '
                       'ZPROCESSIDTS) VALUES (?, ?, ?, ?, ?)', transactions)
        db.executemany('INSERT INTO ACHANGE (ZTRANSACTIONID, ZCHANGETYPE, ZENTITY, ZENTITYPK) '
                       'VALUES (?, ?, ?, ?)', changes)
        db.commit()
        db.close()
        return str(path)

    def run_parser(self, *files):
        context = SimpleNamespace(
            get_files_found=lambda: list(files),
            get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, source = parser.photosChangeHistory.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows], source

    def test_counts_strings_and_entities(self):
        path = self.store(MAIN, [(1, 600000000.0, 3, 1, 2)], [
            (1, 0, 3, 10), (1, 0, 3, 11), (1, 1, 7, 1), (1, 1, 7, 2), (1, 1, 3, 10), (1, 2, 3, 12)])
        rows, source = self.run_parser(path)
        self.assertEqual(rows, [{
            'Timestamp': datetime(2020, 1, 6, 10, 40, tzinfo=timezone.utc),
            'Library': 'Main',
            'Transaction Row': 1,
            'Client in Context Name': 'com.example.client',
            'Context Name (as stored)': STRINGS[2][1],
            'Bundle ID': 'com.example.daemon',
            'Process (as stored)': 'daemon',
            'Inserts': 2, 'Updates': 3, 'Deletes': 1,
            'Inserted Entities': 'Asset (2)',
            'Updated Entities': 'Album (2), Asset (1)',
            'Deleted Entities': 'Asset (1)',
        }])
        self.assertEqual(source, path)

    def test_transaction_without_changes_or_strings(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, None, None, 99)]))
        self.assertEqual(len(rows), 1)
        for name in ('Client in Context Name', 'Context Name (as stored)', 'Bundle ID',
                     'Process (as stored)', 'Inserted Entities', 'Updated Entities',
                     'Deleted Entities'):
            self.assertEqual(rows[0][name], '', name)
        for name in ('Inserts', 'Updates', 'Deletes'):
            self.assertEqual(rows[0][name], 0, name)

    def test_missing_time_stays_blank(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, None, 4, 1, 2)]))
        self.assertEqual(rows[0]['Timestamp'], '')

    def test_client_only_from_photokit_context(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 3, 1, 2), (2, 2.0, 4, 1, 2)]))
        self.assertEqual([row['Client in Context Name'] for row in rows], ['com.example.client', ''])

    def test_deleted_record_beside_an_updated_asset_is_not_a_deleted_asset(self):
        rows, _ = self.run_parser(self.store(MAIN, [(1, 1.0, 3, 1, 2)], [(1, 1, 3, 10), (1, 2, 7, 1)]))
        self.assertEqual((rows[0]['Deleted Entities'], rows[0]['Updated Entities']), ('Album (1)', 'Asset (1)'))

    def test_unknown_entity_and_change_type(self):
        with mock.patch.object(parser, 'logfunc') as log:
            rows, _ = self.run_parser(
                self.store(MAIN, [(1, 1.0, 4, 1, 2)], [(1, 0, 55, 1), (1, 9, 3, 1)]))
        log.assert_called_once()
        self.assertEqual(rows[0]['Inserted Entities'], 'entity 55 (1)')
        self.assertEqual((rows[0]['Inserts'], rows[0]['Updates'], rows[0]['Deletes']), (1, 0, 0))

    def test_image_playground_library_is_matched_and_named(self):
        patterns = parser.__artifacts_v2__['photosChangeHistory']['paths']
        self.assertTrue(any(fnmatch.fnmatchcase('x/' + PLAYGROUND, pattern) for pattern in patterns))
        paths = [self.store(path, [(1, 1.0, 4, 1, 2)], [(1, 0, 3, 1)])
                 for path in (MAIN, SYNDICATION, PLAYGROUND, 'copy/Syndication.photoslibrary/' + MAIN)]
        rows, source = self.run_parser(*paths)
        self.assertEqual(sorted(row['Library'] for row in rows),
                         ['GenerativePlayground', 'Main', 'Main', 'Syndication'])
        self.assertEqual(set(source.split('\n')), set(paths))

    def test_both_libraries_in_time_order(self):
        main = self.store(MAIN, [(1, 30.0, 4, 1, 2), (2, 10.0, 4, 1, 2)])
        syndication = self.store(SYNDICATION, [(1, 20.0, 4, 1, 2)])
        rows, source = self.run_parser(syndication, syndication + '-wal', main, main + '-shm')
        self.assertEqual([(row['Library'], row['Transaction Row']) for row in rows],
                         [('Main', 2), ('Syndication', 1), ('Main', 1)])
        self.assertEqual(source.split('\n'), [main, syndication])

    def test_store_without_rows_or_history_tables(self):
        self.assertEqual(self.run_parser(self.store(MAIN))[0], [])
        path = self.root / SYNDICATION
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE ZASSET (Z_PK INTEGER)')
        db.close()
        self.assertEqual(self.run_parser(str(path))[0], [])
        self.assertEqual(self.run_parser(), ([], ''))

    def drop(self, path, statement):
        db = sqlite3.connect(path)
        db.execute(statement)
        db.commit()
        db.close()

    def test_counts_blank_without_change_table(self):
        path = self.store(MAIN, [(1, 1.0, 4, 1, 2)], [(1, 0, 3, 1)])
        self.drop(path, 'DROP TABLE ACHANGE')
        rows, _ = self.run_parser(path)
        self.assertEqual([rows[0][name] for name in BLANKED], [''] * len(BLANKED))
        self.assertEqual(rows[0]['Bundle ID'], 'com.example.daemon')

    def test_counts_blank_without_change_type_column(self):
        path = self.store(MAIN, [(1, 1.0, 4, 1, 2)], [(1, 0, 3, 1)])
        self.drop(path, 'ALTER TABLE ACHANGE DROP COLUMN ZCHANGETYPE')
        rows, _ = self.run_parser(path)
        self.assertEqual([rows[0][name] for name in BLANKED], [''] * len(BLANKED))

    def test_ancestor_folder_name_does_not_make_syndication(self):
        path = self.store('copy/OldSyndication.photoslibrary/' + MAIN, [(1, 1.0, 4, 1, 2)])
        rows, _ = self.run_parser(path)
        self.assertEqual(rows[0]['Library'], 'Main')

    def test_strings_blank_without_key_column(self):
        path = self.store(MAIN, [(1, 1.0, None, None, None), (2, 2.0, 3, 1, 2)])
        db = sqlite3.connect(path)
        db.execute('DROP TABLE ATRANSACTIONSTRING')
        db.execute('CREATE TABLE ATRANSACTIONSTRING (ZNAME VARCHAR)')
        db.executemany('INSERT INTO ATRANSACTIONSTRING VALUES (?)', [(name,) for _, name in STRINGS])
        db.commit()
        db.close()
        with mock.patch.object(parser, 'logfunc') as log:
            rows, _ = self.run_parser(path)
        log.assert_called_once()
        self.assertIn(f'{len(STRINGS)} row(s) of ATRANSACTIONSTRING', log.call_args.args[0])
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual((row['Context Name (as stored)'], row['Bundle ID'],
                              row['Process (as stored)']), ('', '', ''))

    def test_only_the_keyless_strings_are_skipped(self):
        path = self.store(MAIN, [(1, 1.0, 3, 1, 2)])
        db = sqlite3.connect(path)
        db.execute('DROP TABLE ATRANSACTIONSTRING')
        db.execute('CREATE TABLE ATRANSACTIONSTRING (Z_PK INTEGER, ZNAME VARCHAR)')
        db.executemany('INSERT INTO ATRANSACTIONSTRING VALUES (?, ?)', STRINGS + [(None, 'unrelated')])
        db.commit()
        db.close()
        with mock.patch.object(parser, 'logfunc') as log:
            rows, _ = self.run_parser(path)
        self.assertEqual(rows[0]['Bundle ID'], dict(STRINGS)[1])
        self.assertIn('1 row(s) of ATRANSACTIONSTRING', log.call_args.args[0])

    def test_counts_blank_without_transaction_key(self):
        path = self.store(MAIN, [(1, 1.0, 4, 1, 2), (2, 1.0, 4, 1, 2)], [(None, 0, 3, 1), (1, 1, 3, 1)])
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE T AS SELECT ZBUNDLEIDTS, ZCONTEXTNAMETS, ZPROCESSIDTS, ZTIMESTAMP '
                   'FROM ATRANSACTION')
        db.execute('DROP TABLE ATRANSACTION')
        db.execute('ALTER TABLE T RENAME TO ATRANSACTION')
        db.commit()
        db.close()
        rows, _ = self.run_parser(path)
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual([row[name] for name in BLANKED], [''] * len(BLANKED))
            self.assertEqual(row['Bundle ID'], 'com.example.daemon')

    def test_real_change_type_is_counted(self):
        path = self.store(MAIN, [(1, 1.0, 4, 1, 2)])
        db = sqlite3.connect(path)
        # REAL affinity keeps 1.0 as a float; the INTEGER column of the usual schema would not.
        db.execute('DROP TABLE ACHANGE')
        db.execute('CREATE TABLE ACHANGE (Z_PK INTEGER PRIMARY KEY, ZCHANGETYPE REAL, ZENTITY INTEGER, '
                   'ZENTITYPK INTEGER, ZTRANSACTIONID INTEGER)')
        db.executemany('INSERT INTO ACHANGE (ZTRANSACTIONID, ZCHANGETYPE, ZENTITY, ZENTITYPK) '
                       'VALUES (?, ?, ?, ?)', [(1, 1.0, 3, 1), (1, 2.0, 7, 1)])
        db.commit()
        db.close()
        rows, _ = self.run_parser(path)
        self.assertEqual((rows[0]['Updates'], rows[0]['Deletes']), (1, 1))
        self.assertEqual(rows[0]['Deleted Entities'], 'Album (1)')

    def test_blob_context_name_has_no_client(self):
        path = self.store(MAIN, [(1, 1.0, 5, 1, 2)])
        db = sqlite3.connect(path)
        db.execute('INSERT INTO ATRANSACTIONSTRING VALUES (5, ?)', (b'PhotoKit changes: com.example.x',))
        db.commit()
        db.close()
        rows, _ = self.run_parser(path)
        self.assertEqual(rows[0]['Client in Context Name'], '')
        self.assertEqual(rows[0]['Context Name (as stored)'], b'PhotoKit changes: com.example.x')

    def test_absent_column_reads_as_blank(self):
        path = self.store(MAIN, [(1, 1.0, 3, 1, 2)])
        db = sqlite3.connect(path)
        db.execute('ALTER TABLE ATRANSACTION DROP COLUMN ZCONTEXTNAMETS')
        db.commit()
        db.close()
        rows, _ = self.run_parser(path)
        self.assertEqual((rows[0]['Context Name (as stored)'], rows[0]['Bundle ID']),
                         ('', 'com.example.daemon'))


if __name__ == '__main__':
    unittest.main()
