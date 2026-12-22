"""AllTrails recordings and track points, read from a synthetic store."""
import pathlib
import sqlite3
import tempfile
import unittest
from unittest.mock import MagicMock

from scripts.artifacts import allTrails

UNIX = 1700000000
COCOA = UNIX - 978307200


def encode(points):
    """Encode integer points as a polyline: a delta per value, zigzag, five bits a character."""
    text = ''
    previous = [0] * len(points[0])
    for point in points:
        for index, value in enumerate(point):
            delta = value - previous[index]
            previous[index] = value
            number = ~(delta << 1) if delta < 0 else delta << 1
            while number >= 0x20:
                text += chr((0x20 | (number & 0x1f)) + 63)
                number >>= 5
            text += chr(number + 63)
    return text


POINTS = [(1000000, -2000000), (1000010, -2000020), (999990, -1999980)]
TIMED = [(lat, lon, 300, (UNIX + second) * 100 + 50, 1, 1)
         for second, (lat, lon) in enumerate(POINTS)]


class AllTrailsRecordingTests(unittest.TestCase):
    def _run(self, name, maps, segments, users=()):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = pathlib.Path(folder.name) / 'AllTrails.sqlite'
        db = sqlite3.connect(path)
        db.executescript('''
            CREATE TABLE ZPROFILE (Z_PK INTEGER PRIMARY KEY, ZREMOTEID INTEGER, ZUSER INTEGER);
            CREATE TABLE ZUSER (Z_PK INTEGER PRIMARY KEY, ZREMOTEID INTEGER, ZUSERNAME TEXT);
            CREATE TABLE ZATTRIBUTE (Z_PK INTEGER PRIMARY KEY, ZUID TEXT);
            CREATE TABLE ZMAP (Z_PK INTEGER PRIMARY KEY, ZNAME TEXT, ZACTIVITY INTEGER,
                               ZPROFILE INTEGER, ZUSER INTEGER);
            CREATE TABLE ZTRACK (Z_PK INTEGER PRIMARY KEY, ZNAME TEXT, ZMAP INTEGER,
                                 ZDISTANCETOTAL FLOAT, ZTIMETOTAL INTEGER, ZTIMEMOVING INTEGER,
                                 ZSPEEDAVERAGE FLOAT);
            CREATE TABLE ZLINETIMEDSEGMENT (Z_PK INTEGER PRIMARY KEY, ZTRACK INTEGER,
                                            ZSEQUENCENUM INTEGER, ZDATETIMESTART TIMESTAMP,
                                            ZDATETIMESTOP TIMESTAMP, ZPOINTSDATA TEXT,
                                            ZNDIMENSIONALDATA TEXT);
            INSERT INTO ZPROFILE VALUES (1, 77, 5);
            INSERT INTO ZATTRIBUTE VALUES (9, 'hiking');''')
        db.executemany('INSERT INTO ZUSER VALUES (?,?,?)', users)
        for number, (profile, user) in enumerate(maps, 1):
            db.execute('INSERT INTO ZMAP VALUES (?,?,9,?,?)', (number, f'Map {number}', profile, user))
            db.execute('INSERT INTO ZTRACK VALUES (?,NULL,?,100.0,60,50,2.0)', (number, number))
        db.executemany('INSERT INTO ZLINETIMEDSEGMENT VALUES (NULL,?,?,?,?,?,?)', segments)
        db.commit()
        db.close()
        context = MagicMock()
        context.get_files_found.return_value = [str(path)]
        function = getattr(allTrails, name)
        headers, rows, _ = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_decoder_reads_the_documented_example(self):
        # The example string and points of Google's encoded polyline format page.
        self.assertEqual(allTrails._decode_deltas('_p~iF~ps|U_ulLnnqC_mqNvxq`@', 2),  # pylint: disable=protected-access
                         [(3850000, -12020000), (4070000, -12095000), (4325200, -12645300)])

    def test_decoder_refuses_a_cut_string(self):
        text = encode(POINTS)
        for cut in (text[:-1], text + '_', text + '?', '\x01'):
            with self.subTest(cut=cut), self.assertRaises(ValueError):
                allTrails._decode_deltas(cut, 2)  # pylint: disable=protected-access

    def test_two_segments_stay_one_recording(self):
        segments = [(1, 2, COCOA + 100, COCOA + 160, encode(POINTS), None),
                    (1, 1, COCOA, COCOA + 60, encode(POINTS[:2]), None)]
        rows = self._run('allTrailsRecordings', [(1, None)], segments)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Recording Start'].timestamp(), UNIX)
        self.assertEqual(rows[0]['Recording Stop'].timestamp(), UNIX + 160)
        self.assertEqual((rows[0]['Track Points'], rows[0]['Activity']), (5, 'hiking'))
        self.assertEqual((rows[0]['First Point Time'], rows[0]['Last Point Time']), ('', ''))
        points = self._run('allTrailsTrackPoints', [(1, None)], segments)
        self.assertEqual([(row['Segment'], row['Point']) for row in points],
                         [(1, 1), (1, 2), (2, 1), (2, 2), (2, 3)])
        self.assertEqual({row['Point Time'] for row in points}, {''})

    def test_point_times_need_equal_coordinates(self):
        rows = self._run('allTrailsTrackPoints', [(1, None)],
                         [(1, 1, None, None, encode(POINTS), encode(TIMED))])
        self.assertEqual([row['Point Time'].timestamp() for row in rows], [UNIX, UNIX + 1, UNIX + 2])
        self.assertEqual((rows[0]['Latitude'], rows[0]['Longitude']), (10.0, -20.0))
        moved = [(TIMED[0][0] + 1, *TIMED[0][1:]), *TIMED[1:]]
        for other in (moved, TIMED[:2]):
            with self.subTest(points=len(other)):
                rows = self._run('allTrailsTrackPoints', [(1, None)],
                                 [(1, 1, None, None, encode(POINTS), encode(other))])
                self.assertEqual([row['Point Time'] for row in rows], ['', '', ''])

    def test_a_damaged_segment_keeps_the_recording(self):
        rows = self._run('allTrailsRecordings', [(1, None)],
                         [(1, 1, COCOA, COCOA + 60, encode(POINTS)[:-1], None)])
        self.assertEqual([row['Track Points'] for row in rows], [0])

    def test_linked_to_profile(self):
        users = [(1, 77, 'same'), (2, 88, 'other'), (3, None, 'blank')]
        maps = [(1, None), (None, 1), (None, 2), (None, 3), (None, None), (2, None)]
        rows = self._run('allTrailsRecordings', maps, [], users)
        self.assertEqual([row['Linked To Profile'] for row in rows],
                         ['Yes', 'Yes', 'No', 'Not recorded', 'Not recorded', 'No'])


if __name__ == '__main__':
    unittest.main()
