"""knowledgeC - Sync Peers, on synthetic knowledgeC.db stores.

One row per ZSYNCPEER row, with the events whose source carries that device ID. Events with
no device ID are counted for no peer, and a peer without events keeps its row.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import knowledgeCAppStreams  # pylint: disable=wrong-import-position


def _time(cocoa):
    return datetime.fromtimestamp(cocoa + 978307200, timezone.utc)


class SyncPeersTest(unittest.TestCase):
    def run_artifact(self, model=True, table=True):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'knowledgeC.db')
            db = sqlite3.connect(path)
            db.executescript('''
                CREATE TABLE ZSOURCE (Z_PK INTEGER PRIMARY KEY, ZDEVICEID VARCHAR);
                CREATE TABLE ZOBJECT (Z_PK INTEGER PRIMARY KEY, ZSOURCE INTEGER,
                    ZSTREAMNAME VARCHAR, ZSTARTDATE TIMESTAMP);
                INSERT INTO ZSOURCE VALUES (1, 'PEER-A'), (2, 'PEER-A'), (3, NULL);
                INSERT INTO ZOBJECT VALUES (1, 1, '/app/usage', 700000300),
                    (2, 2, '/app/usage', 700000100), (3, 1, '/device/isLocked', 700000500),
                    (4, 3, '/app/usage', 700009999), (5, NULL, '/app/usage', 700009999);
            ''')
            if table:
                extra = ', ZMODEL VARCHAR' if model else ''
                db.executescript(f'''
                    CREATE TABLE ZSYNCPEER (Z_PK INTEGER PRIMARY KEY, ZLASTSEENDATE TIMESTAMP,
                        ZDEVICEID VARCHAR, ZRAPPORTID VARCHAR{extra});
                    INSERT INTO ZSYNCPEER (Z_PK, ZLASTSEENDATE, ZDEVICEID, ZRAPPORTID) VALUES
                        (1, 700000200, 'PEER-A', 'RAPPORT-A'), (2, NULL, 'SELF', NULL),
                        (3, 700000400, NULL, 'RAPPORT-B');
                ''')
                if model:
                    db.execute("UPDATE ZSYNCPEER SET ZMODEL = 'iPad1,1' WHERE Z_PK = 1")
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [path],
                                      get_relative_path=os.path.basename)
            headers, rows, _ = knowledgeCAppStreams.knowledgeC_SyncPeers.__wrapped__(context)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return rows

    def test_each_peer_has_one_row_with_its_own_events(self):
        self.assertEqual(self.run_artifact(), [
            ('', '', '', 'SELF', None, None, 0, ''),
            (_time(700000200), _time(700000100), _time(700000500), 'PEER-A', 'iPad1,1',
             'RAPPORT-A', 3, '/app/usage (2), /device/isLocked (1)'),
            (_time(700000400), '', '', None, None, 'RAPPORT-B', 0, ''),
        ])

    def test_store_without_a_model_column_keeps_its_rows(self):
        rows = self.run_artifact(model=False)
        self.assertEqual([row[3] for row in rows], ['SELF', 'PEER-A', None])
        self.assertEqual([row[4] for row in rows], [None, None, None])

    def test_store_without_the_table_has_no_rows(self):
        self.assertEqual(self.run_artifact(table=False), [])


if __name__ == '__main__':
    unittest.main()
