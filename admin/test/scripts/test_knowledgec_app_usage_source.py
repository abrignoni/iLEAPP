"""Source Device ID in knowledgeC - App Usage and App Usage End, on a synthetic store.

A row whose source carries another device's ID shows it, every other row is blank, and no
row is lost when it has no source or the store has no such column.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import knowledgeC  # pylint: disable=wrong-import-position


class AppUsageSourceTest(unittest.TestCase):
    def rows(self, function, column=True):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'knowledgeC.db')
            db = sqlite3.connect(path)
            db.executescript(f'''
                CREATE TABLE ZSOURCE (Z_PK INTEGER PRIMARY KEY, ZBUNDLEID VARCHAR
                    {', ZDEVICEID VARCHAR' if column else ''});
                CREATE TABLE ZOBJECT (Z_PK INTEGER PRIMARY KEY, ZSOURCE INTEGER,
                    ZSTREAMNAME VARCHAR, ZVALUESTRING VARCHAR, ZSTARTDATE TIMESTAMP,
                    ZENDDATE TIMESTAMP, ZCREATIONDATE TIMESTAMP);
                INSERT INTO ZSOURCE (Z_PK) VALUES (1), (2);
                INSERT INTO ZOBJECT VALUES
                    (1, NULL, '/app/usage', 'app.none', 700000000, 700000010, 700000010),
                    (2, 1, '/app/usage', 'app.peer', 700000100, 700000110, 700000110),
                    (3, 2, '/app/usage', 'app.blank', 700000200, 700000210, 700000210),
                    (4, 1, '/device/isLocked', 'other', 700000300, 700000310, 700000310);
            ''')
            if column:
                db.execute("UPDATE ZSOURCE SET ZDEVICEID = 'PEER' WHERE Z_PK = 1")
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [path])
            headers, rows, _ = function.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [(row[names.index('Application')], row[names.index('Source Device ID')])
                for row in rows]

    def test_both_reports_show_the_source_device(self):
        for function in (knowledgeC.knowledgeC_AppUsage, knowledgeC.knowledgeC_AppUsage_EndTime):
            self.assertEqual(self.rows(function), [
                ('app.none', None), ('app.peer', 'PEER'), ('app.blank', None)])

    def test_store_without_the_column_keeps_its_rows(self):
        for function in (knowledgeC.knowledgeC_AppUsage, knowledgeC.knowledgeC_AppUsage_EndTime):
            self.assertEqual(self.rows(function, column=False), [
                ('app.none', None), ('app.peer', None), ('app.blank', None)])


if __name__ == '__main__':
    unittest.main()
