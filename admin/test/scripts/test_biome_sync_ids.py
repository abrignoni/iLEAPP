"""Identifiers in the Biome sync.db artifacts. Every store here is synthetic.

Session ID is shown as stored when it is text and as hex only when it is a blob, and
IDS Device ID is empty, with no row lost, on a DevicePeer table without that column.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import biomeSync  # pylint: disable=wrong-import-position

TEXT_SESSION = '00000000-0000-4000-8000-000000000001'
BLOB_SESSION = bytes(range(16))


class BiomeSyncIdsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = os.path.join(folder.name, 'sync.db')

    def build(self, ids_column):
        extra = ', ids_device_identifier TEXT' if ids_column else ''
        db = sqlite3.connect(self.path)
        db.executescript(f'''
            CREATE TABLE DevicePeer (device_identifier TEXT, me INTEGER, name TEXT,
                model STRING, platform INTEGER, last_sync_date REAL{extra});
            CREATE TABLE SyncSessionLog (session_id BLOB, transport INTEGER, reason INTEGER);
            CREATE TABLE AtomMergedLog (session_id BLOB, message_id INTEGER, stream TEXT,
                merge_result INTEGER, owning_site_identifier TEXT,
                relayed_by_site_identifier TEXT, synced_at REAL, event_created_at REAL);
            CREATE TABLE SyncMessageLog (session_id BLOB, message_id INTEGER, timestamp REAL,
                device_identifier TEXT, reachable INTEGER, is_reciprocal INTEGER,
                atom_batch_bytes INTEGER);
            INSERT INTO DevicePeer (device_identifier, me, name, model, platform, last_sync_date)
                VALUES ('LOCAL', 1, '', '21A1', 2, NULL), ('PEER', 0, '', '21R1', 6, 1700000000);
        ''')
        if ids_column:
            db.execute("UPDATE DevicePeer SET ids_device_identifier = 'IDS-PEER' WHERE me = 0")
        for number, session in enumerate((TEXT_SESSION, BLOB_SESSION), 1):
            db.execute('INSERT INTO SyncSessionLog VALUES (?, 2, 1)', (session,))
            db.execute("INSERT INTO AtomMergedLog VALUES (?, ?, 'S', 1, 'LOCAL', 'X', ?, 0)",
                       (session, number, 700000000 + number))
            db.execute("INSERT INTO SyncMessageLog VALUES (?, ?, ?, 'PEER', 1, 0, 0)",
                       (session, number, 700000000 + number))
        db.commit()
        db.close()

    def run_artifact(self, function):
        context = SimpleNamespace(get_files_found=lambda: [self.path],
                                  get_apple_os_version=lambda build, family: '')
        headers, rows, _ = function.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows]

    def test_session_id_is_text_as_stored_and_hex_for_a_blob(self):
        self.build(ids_column=True)
        for function in (biomeSync.biome_sync_merged_events, biomeSync.biome_sync_messages):
            rows = self.run_artifact(function)
            self.assertEqual([r['Session ID'] for r in rows],
                             [TEXT_SESSION, BLOB_SESSION.hex().upper()])
            self.assertEqual([r['Session Transport (as stored)'] for r in rows], [2, 2])

    def test_ids_device_id_is_reported(self):
        self.build(ids_column=True)
        rows = self.run_artifact(biomeSync.biome_sync)
        self.assertEqual([r['IDS Device ID'] for r in rows], [None, 'IDS-PEER'])
        self.assertEqual([r['OS Build'] for r in rows], ['21A1', '21R1'])
        self.assertEqual([r['Local Device'] for r in rows], ['Yes', ''])

    def test_store_without_the_ids_column_keeps_its_rows(self):
        self.build(ids_column=False)
        rows = self.run_artifact(biomeSync.biome_sync)
        self.assertEqual([r['Device ID'] for r in rows], ['LOCAL', 'PEER'])
        self.assertEqual([r['IDS Device ID'] for r in rows], [None, None])
        self.assertEqual([r['Device Type'] for r in rows], ['iPhone', 'Watch'])


if __name__ == '__main__':
    unittest.main()
