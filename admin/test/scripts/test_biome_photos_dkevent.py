"""The _DKEvent.Photos streams: activity, identifier, subset, asset state and a stream file that cannot be read.

SYNTHETIC records: the messages are encoded here and handed to the module in place of the SEGB reader.
"""
import os
import sqlite3
import struct
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts import blackboxprotobuf
from scripts.artifacts import biomeDKEventStreams, biomePhotos
from scripts.artifacts.biomeDKEventStreams import TYPESS
from scripts.ccl_segb.ccl_segb_common import EntryState

LIVE, TRASHED, GONE = (f'ABCDEF0{n}-0000-4000-8000-000000000000' for n in (1, 2, 3))
START = 700000000.25
# The bundled encoder has no 'str' type, so the stream name is encoded as bytes.
ENCODE = {**TYPESS, '1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}, 'name': ''}}


def event(identifier, subset=None, offset=-14400):
    entries = [{'1': b'_DKPhotosMetadataKey.identifier', '2': {'3': identifier.encode()}}]
    if subset:
        entries.append({'1': b'_DKPhotosMetadataKey.subset', '2': {'3': subset.encode()}})
    message = {'1': {'1': b'/photos/test'}, '2': START, '3': START, '5': b'guid', '7': entries, '10': offset}
    return bytes(blackboxprotobuf.encode_message(message, ENCODE))


def record(offset, data, state=EntryState.Written):
    return SimpleNamespace(state=state, data=data, data_start_offset=offset,
                           timestamp1=datetime(2023, 3, 8, 20, 26, 43))


class PhotosDKEventTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = temp.name
        self.records = {}

    def stream(self, name, records, folder='local'):
        path = os.path.join(self.root, 'Biome', 'streams', 'restricted', name, *folder.split('/'), '700000000000000')
        os.makedirs(os.path.dirname(path))
        open(path, 'wb').close()
        self.records[path] = records

    def library(self, trashed_date=START + 3):
        path = os.path.join(self.root, 'mobile', 'Media', 'PhotoData', 'Photos.sqlite')
        os.makedirs(os.path.dirname(path))
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE ZASSET (ZUUID TEXT, ZFILENAME TEXT, ZTRASHEDSTATE INTEGER, ZTRASHEDDATE REAL)')
        db.executemany('INSERT INTO ZASSET VALUES (?,?,?,?)',
                       [(LIVE, 'IMG_1.HEIC', 0, None), (TRASHED, 'IMG_2.MOV', 1, trashed_date)])
        db.commit()
        db.close()
        self.records[path] = None

    def run_module(self):
        def read(path):
            records = self.records[path]
            if isinstance(records, Exception):
                raise records
            return iter(records)
        context = SimpleNamespace(get_files_found=lambda: list(self.records),
                                  get_relative_path=lambda path: os.path.relpath(path, self.root))
        with mock.patch.object(biomePhotos, 'read_segb_file', side_effect=read), \
                mock.patch.object(biomePhotos, 'logfunc') as log:
            headers, rows, source = biomePhotos.get_biomePhotosDKEvent.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows], ' '.join(str(c.args[0]) for c in log.call_args_list), source

    def test_rows_name_the_activity_the_asset_and_its_state(self):
        self.library()
        self.stream('_DKEvent.Photos.Deletes.All', [record(8, event(TRASHED)), record(64, event(GONE))])
        self.stream('_DKEvent.Photos.Share.All', [record(8, event(LIVE.lower(), 'com.example.Destination'))])
        rows, logged, source = self.run_module()
        self.assertEqual([(r['Activity'], r['Photos Library State'], r['Filename'], r['Subset']) for r in rows],
                         [('Deletes.All', 'Trashed', 'IMG_2.MOV', ''),
                          ('Deletes.All', 'Not in Photos.sqlite', '', ''),
                          ('Share.All', 'In library', 'IMG_1.HEIC', 'com.example.Destination')])
        self.assertEqual(rows[0]['Start Timestamp'], datetime(2023, 3, 8, 20, 26, 40, 250000, tzinfo=timezone.utc))
        self.assertEqual(rows[0]['SEGB Timestamp'], datetime(2023, 3, 8, 20, 26, 43, tzinfo=timezone.utc))
        self.assertTrue(rows[0]['Trashed Date'])
        self.assertEqual(rows[1]['Trashed Date'], '')
        self.assertEqual(rows[0]['Device UTC Offset'], 'UTC-04:00')
        self.assertEqual(logged, '')
        self.assertIn('Photos.sqlite', source)

    def test_a_value_that_cannot_be_converted_is_left_empty_and_later_rows_are_kept(self):
        self.library(trashed_date=1e30)
        self.stream('_DKEvent.Photos.Deletes.All',
                    [record(8, event(LIVE, offset=2 ** 63 - 1)), record(64, event(TRASHED)), record(128, event(GONE))])
        with mock.patch.object(biomeDKEventStreams, 'logfunc') as offset_log:
            rows, logged, _ = self.run_module()
        self.assertEqual([(r['Offset'], r['Device UTC Offset'], r['Trashed Date']) for r in rows],
                         [(8, '', ''), (64, 'UTC-04:00', ''), (128, 'UTC-04:00', '')])
        self.assertIn('out of range', str(offset_log.call_args))
        self.assertIn('ZTRASHEDDATE could not be converted', logged)

    def test_without_photos_sqlite_the_state_is_empty(self):
        self.stream('_DKEvent.Photos.Edit.All', [record(8, event(LIVE))])
        rows, _, _ = self.run_module()
        self.assertEqual([(r['Asset Identifier'], r['Photos Library State']) for r in rows], [(LIVE, '')])

    def test_tombstone_and_deleted_records_are_not_read(self):
        self.stream('_DKEvent.Photos.Deletes.All', [record(8, event(LIVE))], 'local/tombstone')
        self.stream('_DKEvent.Photos.Deletes.Old', [record(8, b'', EntryState.Deleted)])
        self.assertEqual(self.run_module()[0], [])

    def test_a_file_that_cannot_be_read_is_logged_and_the_others_are_kept(self):
        self.stream('_DKEvent.Photos.Deletes.All', struct.error('short read'))
        self.stream('_DKEvent.Photos.Edit.All', [record(8, b'\xff\xff'), record(64, event(LIVE))])
        rows, logged, _ = self.run_module()
        self.assertEqual([(r['Activity'], r['Offset']) for r in rows], [('Edit.All', 64)])
        self.assertIn('could not finish reading Deletes.All', logged)
        self.assertIn('offset 8 in Edit.All', logged)


if __name__ == '__main__':
    unittest.main()
