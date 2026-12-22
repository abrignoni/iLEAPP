"""googleMaps segment readers on SYNTHETIC odlh-storage.db stores: activity start and end, path
points, the time built from a point's offset, and stores or segments that hold no path.
"""
import os
import sqlite3
import struct
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import googleMaps as module
from scripts.ilapfuncs import convert_unix_ts_to_utc

START = 1_700_000_000


def varint(value):
    out = bytearray()
    while value > 0x7F:
        out.append(value & 0x7F | 0x80)
        value >>= 7
    return bytes(out + bytes([value]))


def field(number, data):
    return varint(number << 3 | 2) + varint(len(data)) + data


def e7(*degrees):
    return b''.join(struct.pack('<i', round(value * 1e7)) for value in degrees)


def pair(lat, lon):
    return b'\x0d' + e7(lat) + b'\x15' + e7(lon)


ACTIVITY = field(3, field(2, field(1, pair(10.5, -20.25)) + field(2, pair(11.5, -21.25))))


def path_segment(lats, lons, offsets):
    return field(3, field(3, field(4, e7(*lats)) + field(5, e7(*lons))
                          + field(6, b''.join(varint(o) for o in offsets))))


class GoogleMapsSegmentTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name

    def store(self, name, rows):
        path = os.path.join(self.root, name, 'odlh-storage.db')
        os.makedirs(os.path.dirname(path))
        db = sqlite3.connect(path)
        db.execute('''CREATE TABLE semantic_segment_table (segment_id, obfuscated_gaia_id,
            start_timestamp_seconds, end_timestamp_seconds, timestamp_millis, segment_type,
            semantic_segment, shown_in_timeline, is_finalized, hierarchy_level)''')
        db.executemany('INSERT INTO semantic_segment_table VALUES (?,?,?,?,?,?,?,NULL,1,0)', rows)
        db.commit()
        db.close()
        return path

    @staticmethod
    def run_artifact(function, *files):
        headers, rows, source = function.__wrapped__(SimpleNamespace(get_files_found=lambda: list(files)))
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row, strict=True)) for row in rows], source

    def test_activity_and_path_segments(self):
        blob = path_segment([1, 2, 3], [4, 5, 6], [0, 7, 200])
        path = self.store('a', [('act', 'g', START, START + 60, START * 1000, 2, ACTIVITY),
                                ('path', 'g', START + 100, START + 9000, START * 1000, 3, blob)])
        rows, _ = self.run_artifact(module.googleMapsSemanticSegments, path)
        segments = {row['Segment ID']: row for row in rows}
        columns = ('Activity Start Latitude', 'Activity Start Longitude', 'Activity End Latitude',
                   'Activity End Longitude', 'Path Point Count')
        self.assertEqual([segments['act'][c] for c in columns], [10.5, -20.25, 11.5, -21.25, ''])
        self.assertEqual([segments['path'][c] for c in columns], ['', '', '', '', 3])

        points, source = self.run_artifact(module.googleMapsPathPoints, path)
        self.assertEqual([(p['Latitude'], p['Longitude'], p['Offset (as stored)'], p['Point Number'])
                          for p in points], [(1.0, 4.0, 0, 1), (2.0, 5.0, 7, 2), (3.0, 6.0, 200, 3)])
        self.assertEqual(points[2]['Point Time (derived)'], convert_unix_ts_to_utc(START + 100 + 200 * 60))
        self.assertEqual({p['Segment ID'] for p in points}, {'path'})
        self.assertEqual(source, path)

    def test_a_point_without_an_offset_has_no_time(self):
        path = self.store('a', [('p', 'g', START, START + 60, 0, 3, path_segment([1, 2], [3, 4], [5]))])
        points, _ = self.run_artifact(module.googleMapsPathPoints, path)
        self.assertEqual([(p['Point Time (derived)'], p['Offset (as stored)']) for p in points],
                         [(convert_unix_ts_to_utc(START + 300), 5), ('', '')])

    def test_every_store_read_is_a_source_and_damage_costs_one_segment(self):
        good = path_segment([1], [2], [0])
        first = self.store('a', [('bad', 'g', START, START, 0, 3, good[:-3]), ('null', 'g', START, START, 0, 3, None),
                                 ('ok', 'g', START, START, 0, 3, good)])
        second = self.store('b', [('act', 'g', START, START, 0, 2, ACTIVITY)])
        points, source = self.run_artifact(module.googleMapsPathPoints, first, second)
        self.assertEqual([p['Segment ID'] for p in points], ['ok'])
        self.assertEqual(source, f'{first}\n{second}')


if __name__ == '__main__':
    unittest.main()
