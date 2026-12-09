#!/usr/bin/env python3
"""Opt-in structural checks of the routined SafetyCache initiator locations against a local
extraction (see admin/docs/testing/local_corpus_tests.md). Only shapes and timestamp sanity are
asserted; no value from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \\
        python -m pytest admin/test/scripts/test_routined_safety_cache_locations_local_corpus.py -v
"""

import re
import unittest
from pathlib import Path

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase
from scripts.artifacts import routinedSafetyCacheLocations as module
from scripts.ilapfuncs import open_sqlite_db_readonly

STORE = 'Library/Caches/com.apple.routined/SafetyCache.sqlite'
UUID = r'^[0-9A-F]{8}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{4}-[0-9A-F]{12}$'


class _Context:
    def __init__(self, paths):
        self.paths = [str(path) for path in paths]

    def get_files_found(self):
        return self.paths

    def get_relative_path(self, path):
        return Path(path).name


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class SafetyCacheLocationsLocalTest(LocalCorpusTestCase):
    def test_structure(self):
        store = self.fetch(STORE)
        if store is None:
            self.skipTest('no SafetyCache.sqlite in the local image')
        wal = self.fetch(STORE + '-wal')
        con = open_sqlite_db_readonly(str(store))
        expected = con.execute('SELECT count(*) FROM ZSMINITIATORLOCATIONMO').fetchone()[0]
        con.close()
        headers, rows, source = module.routinedSafetyCacheLocations.__wrapped__(
            _Context([store] + ([wal] if wal else [])))
        self.assertEqual(source, str(store))
        self.assertEqual(len(rows), expected, 'one row per table row')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assertTrue(-90 <= row[1] <= 90 and -180 <= row[2] <= 180, 'coordinates in range')
            self.assertTrue(re.match(UUID, row[6]), 'identifier is a UUID')
        self.assertTrue([r[0] for r in rows] == sorted(r[0] for r in rows), 'rows in time order')


if __name__ == '__main__':
    unittest.main()
