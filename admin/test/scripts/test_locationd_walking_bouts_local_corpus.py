#!/usr/bin/env python3
"""Opt-in structural checks of the locationd walking bouts against a local extraction (see
admin/docs/testing/local_corpus_tests.md). Only shapes and timestamp sanity are asserted; no value
from the image is recorded.

    ILEAPP_LOCAL_IMAGE=/path/to/extraction.zip \\
        python -m pytest admin/test/scripts/test_locationd_walking_bouts_local_corpus.py -v
"""

import unittest
from pathlib import Path

from admin.test.scripts.test_local_corpus_artifacts import LOCAL_IMAGE, LocalCorpusTestCase
from scripts.artifacts import locationdWalkingBouts as module
from scripts.ilapfuncs import open_sqlite_db_readonly

STORES = ('mobile/Library/locationd/ColdStorage/cold_encryptedB.db',
          'root/Library/Caches/locationd/cold_encryptedB.db')


class _Context:
    def __init__(self, paths):
        self.paths = [str(path) for path in paths]

    def get_files_found(self):
        return self.paths

    def get_relative_path(self, path):
        return Path(path).name


@unittest.skipUnless(LOCAL_IMAGE, 'set ILEAPP_LOCAL_IMAGE to run local corpus tests')
class WalkingBoutsLocalTest(LocalCorpusTestCase):
    def test_structure(self):
        store_path = next((path for path in STORES if self.fetch(path)), None)
        if store_path is None:
            self.skipTest('no cold_encryptedB.db in the local image')
        store = self.fetch(store_path)
        wal = self.fetch(store_path + '-wal')
        con = open_sqlite_db_readonly(str(store))
        has = con.execute("SELECT 1 FROM sqlite_master WHERE name = 'MobilityBoutMetricsHistory'").fetchone()
        expected = con.execute('SELECT count(*) FROM MobilityBoutMetricsHistory').fetchone()[0] if has else 0
        con.close()
        headers, rows, _ = module.locationdWalkingBouts.__wrapped__(
            _Context([store] + ([wal] if wal else [])))
        self.assertTrue(len(rows) == expected, 'one row per table row')
        self.assert_row_shape(headers, rows)
        for row in rows:
            self.assert_plausible_timestamp(row[0])
            self.assert_plausible_timestamp(row[1])
            self.assertTrue(row[1] >= row[0], 'a bout ends after it starts')
            for value in row[3:7]:
                self.assertTrue(value == '' or value >= 0, 'metrics are blank or not negative')
        self.assertTrue([r[0] for r in rows] == sorted(r[0] for r in rows), 'rows in time order')


if __name__ == '__main__':
    unittest.main()
