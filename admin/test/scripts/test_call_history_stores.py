"""callHistory on constructed stores: the old call_history.db layout and ZADDRESS types."""
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import callHistory

# 2011-12-01 12:00:00 UTC as Unix seconds, and the same instant as Cocoa seconds.
UNIX_TIME = 1322740800
COCOA_TIME = UNIX_TIME - 978307200
EXPECTED_START = datetime(2011, 12, 1, 12, 0, 0, tzinfo=timezone.utc)
EXPECTED_END = datetime(2011, 12, 1, 12, 1, 30, tzinfo=timezone.utc)
CREATE_ZCALLRECORD = ('CREATE TABLE ZCALLRECORD (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, '
                      'ZDURATION FLOAT, ZSERVICE_PROVIDER VARCHAR, ZCALLTYPE INTEGER, '
                      'ZORIGINATED INTEGER, ZADDRESS VARCHAR, ZANSWERED INTEGER, '
                      'ZFACE_TIME_DATA INTEGER, ZDISCONNECTED_CAUSE INTEGER, '
                      'ZISO_COUNTRY_CODE VARCHAR, ZLOCATION VARCHAR)')


def run(root, files):
    context = SimpleNamespace(get_files_found=lambda: [str(f) for f in files],
                              get_relative_path=lambda p: str(Path(p).relative_to(root)))
    return callHistory.callHistory.__wrapped__(context)


class TestCallHistoryStores(unittest.TestCase):
    def test_old_call_history_db_dates_are_read_as_unix_seconds(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db = root / 'mobile/Library/CallHistoryDB/call_history.db'
            db.parent.mkdir(parents=True)
            with sqlite3.connect(db) as conn:
                conn.execute('CREATE TABLE call (ROWID INTEGER PRIMARY KEY, address TEXT, date INTEGER, '
                             'duration INTEGER, flags INTEGER, read INTEGER, face_time_data BLOB, '
                             'country_code TEXT)')
                conn.execute('INSERT INTO call (address, date, duration, flags, read, country_code) '
                             'VALUES (?, ?, ?, ?, ?, ?)', ('+15550100', UNIX_TIME, 90, 5, 1, 'us'))
                conn.execute('INSERT INTO call (address, date, duration, flags, read, country_code) '
                             'VALUES (?, ?, ?, ?, ?, ?)', ('+15550101', UNIX_TIME, 0, 4, 0, 'us'))
            conn.close()
            _, rows, source = run(root, [db])
        self.assertEqual(source, str(db))
        self.assertEqual([(r[0], r[1], r[5], r[6]) for r in rows],
                         [(EXPECTED_START, EXPECTED_END, '+15550100', 'Yes'),
                          (EXPECTED_START, None, '+15550101', 'No')])
        # Columns the old store does not have are blank, not a placeholder.
        self.assertEqual({(r[2], r[9], r[11]) for r in rows}, {(None, None, None)})

    def test_zaddress_null_is_blank_and_blob_is_decoded(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            db = root / 'mobile/Library/CallHistoryDB/CallHistory.storedata'
            db.parent.mkdir(parents=True)
            with sqlite3.connect(db) as conn:
                conn.execute(CREATE_ZCALLRECORD)
                for address in (None, b'+15550102', 'user@example.com'):
                    conn.execute('INSERT INTO ZCALLRECORD (ZDATE, ZDURATION, ZSERVICE_PROVIDER, '
                                 'ZCALLTYPE, ZORIGINATED, ZADDRESS, ZANSWERED, ZDISCONNECTED_CAUSE) '
                                 'VALUES (?, 90, ?, 1, 0, ?, 1, 0)',
                                 (COCOA_TIME, 'com.apple.Telephony', address))
            conn.close()
            _, rows, _ = run(root, [db])
        self.assertEqual(sorted(r[5] for r in rows), ['', '+15550102', 'user@example.com'])
        self.assertEqual({(r[0], r[1]) for r in rows}, {(EXPECTED_START, EXPECTED_END)})

    def test_rows_from_the_temp_store_name_the_temp_store(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            main = root / 'mobile/Library/CallHistoryDB/CallHistory.storedata'
            temp_store = main.with_name('CallHistoryTemp.storedata')
            main.parent.mkdir(parents=True)
            for db, rows in ((main, 0), (temp_store, 1)):
                with sqlite3.connect(db) as conn:
                    conn.execute(CREATE_ZCALLRECORD)
                    for _ in range(rows):
                        conn.execute('INSERT INTO ZCALLRECORD (ZDATE, ZDURATION, ZADDRESS) '
                                     'VALUES (?, 0, ?)', (COCOA_TIME, '+15550103'))
                conn.close()
            _, rows, source = run(root, [main, temp_store])
        self.assertEqual(source, str(temp_store))
        self.assertEqual([r[5] for r in rows], ['+15550103'])

    def test_rows_from_both_stores_carry_their_relative_store_path(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            main = root / 'mobile/Library/CallHistoryDB/CallHistory.storedata'
            temp_store = main.with_name('CallHistoryTemp.storedata')
            main.parent.mkdir(parents=True)
            for db, address in ((main, '+15550104'), (temp_store, '+15550105')):
                with sqlite3.connect(db) as conn:
                    conn.execute(CREATE_ZCALLRECORD)
                    conn.execute('INSERT INTO ZCALLRECORD (ZDATE, ZDURATION, ZADDRESS) '
                                 'VALUES (?, 0, ?)', (COCOA_TIME, address))
                conn.close()
            headers, rows, source = run(root, [main, temp_store])
        self.assertEqual(headers[-1], 'Source File path')
        self.assertEqual(source, '\n'.join([str(main), str(temp_store)]))
        self.assertEqual(sorted((r[5], r[-1]) for r in rows), [
            ('+15550104', str(Path('mobile/Library/CallHistoryDB/CallHistory.storedata'))),
            ('+15550105', str(Path('mobile/Library/CallHistoryDB/CallHistoryTemp.storedata')))])


if __name__ == '__main__':
    unittest.main()
