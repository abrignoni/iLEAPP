#!/usr/bin/env python3
"""Opt-in structural checks of the routined visit artifacts against a local,
non-public extraction (see admin/docs/testing/local_corpus_tests.md). Only shapes and
timestamp sanity are asserted; no value from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \
        python -m pytest admin/test/scripts/test_routined_visits_local_corpus.py -v
"""

import unittest

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase, \
    _Context
from scripts.artifacts.routinedVisits import (routinedCacheVisits, routinedCloudTrips,
                                              routinedCloudVisits)
from scripts.ilapfuncs import does_table_exist_in_db

COORD = r'^-?\d{1,3}\.\d+$'


class _RoutinedLocal(LocalCorpusTestCase):
    SUFFIX = ''
    ARTIFACT = None
    TIME_COLUMNS = ()

    def setUp(self):
        super().setUp()
        self.path = self.fetch(self.SUFFIX)
        if not self.path:
            self.skipTest(f'{self.SUFFIX} not present in the local image')

    def check(self, lat_index, lon_index):
        headers, rows, source = type(self).ARTIFACT.__wrapped__(_Context(self.path))
        self.assertEqual(source, str(self.path))
        self.assert_row_shape(headers, rows)
        for row in rows:
            for i in self.TIME_COLUMNS:
                self.assert_plausible_timestamp(row[i])
            self.assert_matches(row[lat_index], COORD, 'latitude')
            self.assert_matches(row[lon_index], COORD, 'longitude')
        return headers, rows


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class RoutinedCacheVisitsLocalTest(_RoutinedLocal):
    SUFFIX = 'Library/Caches/com.apple.routined/Cache.sqlite'
    ARTIFACT = routinedCacheVisits
    TIME_COLUMNS = (0, 1, 2, 3)

    def test_structure(self):
        _headers, rows = self.check(4, 5)
        for row in rows:
            self.assertIsNotNone(row[0], 'every visit row has an entry time')


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class RoutinedCloudVisitsLocalTest(_RoutinedLocal):
    SUFFIX = 'Library/Caches/com.apple.routined/Cloud-V2.sqlite'
    ARTIFACT = routinedCloudVisits
    TIME_COLUMNS = (0, 1, 2, 3)

    def test_structure(self):
        self.check(4, 5)


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class RoutinedCloudTripsLocalTest(_RoutinedLocal):
    SUFFIX = 'Library/Caches/com.apple.routined/Cloud-V2.sqlite'
    LOCAL = 'Library/Caches/com.apple.routined/Local.sqlite'

    def test_structure(self):
        local = self.fetch(self.LOCAL)
        for suffix in (self.SUFFIX, self.LOCAL):     # rows can still be in the write-ahead log only
            self.fetch(f'{suffix}-wal')
        files = [str(path) for path in (self.path, local) if path]
        context = _Context(self.path)
        context.get_files_found = lambda: files
        headers, rows, source = routinedCloudTrips.__wrapped__(context)
        self.assertEqual(source, '\n'.join(files))
        if not rows:
            self.skipTest('no trips in the local image')
        self.assert_row_shape(headers, rows)

        compared = local and does_table_exist_in_db(
            str(local), 'ZRTLEARNEDLOCATIONOFINTERESTTRANSITIONMO')
        pairs = {'origin': 2, 'destination': 5}
        for row in rows:
            for i in (0, 1):
                self.assertIsNotNone(row[i], 'every trip has a start and an end time')
                self.assert_plausible_timestamp(row[i])
            for end, i in pairs.items():
                if (row[i], row[i + 1]) == (None, None):   # the trip names no visit row
                    continue
                self.assert_matches(row[i], COORD, f'{end} latitude')
                self.assert_matches(row[i + 1], COORD, f'{end} longitude')
                self.assertTrue(abs(row[i]) <= 90 and abs(row[i + 1]) <= 180,
                                f'{end} coordinates outside the valid range')
            self.assert_matches(
                row[9], r'^(Same start and end|Overlaps in time|No)$' if compared else r'^None$',
                'Trip in Local.sqlite')
        for end, i in pairs.items():
            self.assertTrue(any(row[i] is not None for row in rows), f'no trip has {end} coordinates')


if __name__ == '__main__':
    unittest.main()
