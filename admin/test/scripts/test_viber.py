"""viber_call_remnants on a synthetic Contacts.data (every value invented for the test): outgoing,
incoming and NULL call types, the local user read from the Data table, and a store without it.
"""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import viber as module
from scripts.ilapfuncs import convert_cocoa_core_data_ts_to_utc

STORE = 'private/var/mobile/Containers/Shared/AppGroup/A/com.viber/database/Contacts.data'


class ViberCallRemnantsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _store(self, image, with_data=True):
        path = self.root / image / STORE
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.executescript('''
            CREATE TABLE ZRECENT (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, ZRECENTSLINE INTEGER,
                ZCALLLOGMESSAGE INTEGER, ZCALLTYPE VARCHAR, ZDURATION FLOAT);
            INSERT INTO ZRECENT VALUES (1, 700000000, NULL, NULL, 'outgoing_viber', 12.0);
            INSERT INTO ZRECENT VALUES (2, 700000100, NULL, NULL, 'incoming', 3.0);
            INSERT INTO ZRECENT VALUES (3, 700000200, NULL, NULL, NULL, 0.0);
            INSERT INTO ZRECENT VALUES (4, 700000300, 7, NULL, 'outgoing_viber', 1.0);
        ''')
        if with_data:
            db.executescript('''
                CREATE TABLE Data (key VARCHAR, value VARCHAR);
                INSERT INTO Data VALUES ('_myUserName', 'Local Name');
                INSERT INTO Data VALUES ('_myPhoneNumber', '+15550000000');
            ''')
        db.commit()
        db.close()
        return str(path)

    @staticmethod
    def _run(path):
        context = SimpleNamespace(get_source_file_path=lambda name: path, get_files_found=lambda: [path])
        return module.viber_call_remnants.__wrapped__(context)

    def test_outgoing_row_names_the_local_user(self):
        path = self._store('a')
        headers, rows, source = self._run(path)
        self.assertEqual(headers, (('Timestamp - UTC', 'datetime'), 'Caller', 'Call Type', 'Duration'))
        self.assertEqual(rows, [
            (convert_cocoa_core_data_ts_to_utc(700000000), 'Local Name, +15550000000', 'Outgoing Audio Call', 12.0),
            (convert_cocoa_core_data_ts_to_utc(700000100), None, 'Incoming Audio Call', 3.0),
            (convert_cocoa_core_data_ts_to_utc(700000200), None, None, 0.0),
        ])
        self.assertEqual(source, path)

    def test_store_without_data_table(self):
        path = self._store('b', with_data=False)
        _, rows, _ = self._run(path)
        self.assertEqual(rows[0][1], ', ')


if __name__ == '__main__':
    unittest.main()
