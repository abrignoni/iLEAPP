#!/usr/bin/env python3
"""Opt-in structural checks of the AllTrails recordings and track points against a local,
non-public extraction (see admin/docs/testing/local_corpus_tests.md). Only shapes, ranges and
agreement between columns are asserted; no value from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \
        python -m pytest admin/test/scripts/test_alltrails_local_corpus.py -v
"""

import sqlite3
import unittest
from collections import Counter
from contextlib import closing
from datetime import timedelta

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase, \
    _Context
from scripts.artifacts.allTrails import allTrailsRecordings, allTrailsTrackPoints

STORE = 'Documents/AllTrails.sqlite'
SLACK = timedelta(minutes=1)


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class AllTrailsLocalTest(LocalCorpusTestCase):

    def setUp(self):
        super().setUp()
        path = self.fetch(STORE)
        if not path:
            self.skipTest(f'{STORE} not present in the local image')
        self.fetch(STORE + '-wal')
        self.recordings = self.rows(allTrailsRecordings, path)
        self.points = self.rows(allTrailsTrackPoints, path)
        # Counted in the store itself, so points lost by the decoder are noticed.
        with closing(sqlite3.connect(path)) as store:
            self.stored = store.execute('''
                SELECT ZTRACK, COUNT(NULLIF(ZPOINTSDATA, '')), COUNT(NULLIF(ZNDIMENSIONALDATA, ''))
                FROM ZLINETIMEDSEGMENT WHERE ZTRACK IN (SELECT Z_PK FROM ZTRACK)
                GROUP BY ZTRACK''').fetchall()

    def rows(self, artifact, path):
        headers, rows, source = artifact.__wrapped__(_Context(path))
        self.assertEqual(source, str(path))
        self.assert_row_shape(headers, rows)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_recordings(self):
        counts = Counter(point['Track ID'] for point in self.points)
        for row in self.recordings:
            for column in ('Recording Start', 'Recording Stop', 'First Point Time', 'Last Point Time'):
                self.assert_plausible_timestamp(row[column])
            if row['Recording Start'] and row['Recording Stop']:
                self.assertTrue(row['Recording Start'] <= row['Recording Stop'], 'stop before start')
            self.assertEqual(row['Track Points'], counts[row['Track ID']])

    def test_every_stored_segment_gives_points(self):
        shown = Counter(track for track, _ in {(row['Track ID'], row['Segment'])
                                               for row in self.points})
        timed = Counter(track for track, _ in {(row['Track ID'], row['Segment'])
                                               for row in self.points if row['Point Time']})
        for track, with_points, with_times in self.stored:
            self.assertEqual(shown[track], with_points, 'a stored segment gave no points')
            self.assertEqual(timed[track], with_times, 'a segment with stored times shows none')

    def test_points(self):
        recordings = {row['Track ID']: row for row in self.recordings}
        for point in self.points:
            self.assertTrue(-90 <= point['Latitude'] <= 90, 'latitude out of range')
            self.assertTrue(-180 <= point['Longitude'] <= 180, 'longitude out of range')
            time, recording = point['Point Time'], recordings[point['Track ID']]
            self.assert_plausible_timestamp(time)
            # A wrong scale or epoch would put the points outside their own recording.
            if time and recording['Recording Start'] and recording['Recording Stop']:
                self.assertTrue(recording['Recording Start'] - SLACK <= time
                                <= recording['Recording Stop'] + SLACK, 'point outside its recording')


if __name__ == '__main__':
    unittest.main()
