"""Walking bouts: rows from a made-up locationd cold_encryptedB.db.

The table uses the CREATE TABLE text iOS writes. Every value is invented.
"""
import fnmatch
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import locationdWalkingBouts as mod  # pylint: disable=wrong-import-position

SCHEMA = ('CREATE TABLE MobilityBoutMetricsHistory (id INTEGER PRIMARY KEY, startTime FLOAT, '
          'endTime FLOAT, stepCount INTEGER, workoutType INTEGER, terminationReason INTEGER, '
          'numGaitMetrics INTEGER, invalidGradePercentage FLOAT, deviceSide INTEGER, walkingSpeed '
          'FLOAT, doubleSupportPercentage FLOAT, stepLength FLOAT, asymmetryPercentage FLOAT, '
          'segmentsRejectedByIsSwingStanceCycle INTEGER, segmentsRejectedByIsNotRunning INTEGER, '
          'segmentsRejectedByIsFeasibleWalkingSpeed INTEGER, segmentsRejectedByIsPendular INTEGER, '
          'segmentsRejectedByIsSufficientVerticalTwist INTEGER, '
          'segmentsRejectedByIsCadenceConcordant INTEGER, walkingSpeedRejectionStatus INTEGER, '
          'doubleSupportPercentageRejectionStatus INTEGER, stepLengthRejectionStatus INTEGER, '
          'asymmetryPercentageRejectionStatus INTEGER, userHeight FLOAT, isHeightSet INTEGER, '
          'userWeight FLOAT, isWeightSet INTEGER, boundaryType INTEGER, cycleTimeMean FLOAT, '
          'stepLengthEntropy FLOAT, stepLengthPoincareSD1 FLOAT, stepLengthPoincareSD2 FLOAT, '
          'cycleTimeEntropy FLOAT, cycleTimePoincareSD1 FLOAT, cycleTimePoincareSD2 FLOAT, '
          'stepIndexOfHarmonicityAP FLOAT, stepIndexOfHarmonicityML FLOAT, stepIndexOfHarmonicityVT'
          ' FLOAT, swingIndexOfHarmonicityAP FLOAT, swingIndexOfHarmonicityML FLOAT, '
          'swingIndexOfHarmonicityVT FLOAT, recordID TEXT, systemFields BLOB)')
COLUMNS = ('startTime, endTime, stepCount, walkingSpeed, walkingSpeedRejectionStatus, stepLength, '
           'stepLengthRejectionStatus, doubleSupportPercentage, doubleSupportPercentageRejectionStatus, '
           'asymmetryPercentage, asymmetryPercentageRejectionStatus, deviceSide, terminationReason')


class WalkingBoutsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def make(self, rows, schema=SCHEMA):
        folder = self.root / 'private/var/mobile/Library/locationd/ColdStorage'
        folder.mkdir(parents=True)
        path = folder / 'cold_encryptedB.db'
        con = sqlite3.connect(path)
        con.execute(schema)
        if rows:
            con.executemany(f'INSERT INTO MobilityBoutMetricsHistory ({COLUMNS}) '
                            'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', rows)
        con.commit()
        con.close()
        wal = Path(str(path) + '-wal')
        wal.write_bytes(b'')
        return [str(path), str(wal)]

    def run_artifact(self, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return mod.locationdWalkingBouts.__wrapped__(context)

    def test_rows_in_time_order_with_metrics_as_stored(self):
        files = self.make([(700000200.0, 700000260.0, 80, 1.2, 0, 0.6, 0, 28.5, 0, 0.0, 0, 1, 2),
                           (700000000.0, 700000030.5, 40, 1.1, 0, 0.55, 0, 30.0, 0, 12.0, 0, 0, 1)])
        headers, rows, source = self.run_artifact(files)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][0].timestamp(), 978307200 + 700000000)
        self.assertEqual(rows[0][1].timestamp(), 978307200 + 700000030, 'whole seconds')
        self.assertEqual(rows[0][2:7], (40, 1.1, 0.55, 30.0, 12.0))
        self.assertEqual(rows[1][6], 0.0, 'asymmetry 0 at status 0 is a value')
        self.assertEqual(rows[1][7:], (0, 0, 0, 1, 2))
        self.assertEqual(source, files[0])

    def test_zero_with_rejection_status_is_blank(self):
        files = self.make([(700000000.0, 700000020.0, 30, 0.0, 2, 0.0, 2, 0.0, 6, 0.0, 3, 2, 1),
                           (700000100.0, 700000120.0, 30, 1.3, 16, 0.7, 16, 25.0, 4, 5.0, 3, 2, 1)])
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(rows[0][3:7], ('', '', '', ''))
        self.assertEqual(rows[0][7:10], (2, 6, 3))
        self.assertEqual(rows[1][3:7], (1.3, 0.7, 25.0, 5.0), 'non-zero values stay with any status')

    def make_wal_only(self, rows):
        """Rows committed to the -wal and never checkpointed, as on 8 of the 15 images checked."""
        work = self.root / 'work'
        work.mkdir()
        con = sqlite3.connect(work / 'cold_encryptedB.db')
        con.execute('PRAGMA journal_mode=WAL')
        con.execute('PRAGMA wal_autocheckpoint=0')
        con.execute(SCHEMA)
        con.executemany(f'INSERT INTO MobilityBoutMetricsHistory ({COLUMNS}) '
                        'VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', rows)
        con.commit()
        folder = self.root / 'private/var/mobile/Library/locationd/ColdStorage'
        folder.mkdir(parents=True)
        for suffix in ('', '-wal', '-shm'):
            shutil.copyfile(work / f'cold_encryptedB.db{suffix}', folder / f'cold_encryptedB.db{suffix}')
        con.close()
        return [str(folder / f'cold_encryptedB.db{suffix}') for suffix in ('', '-wal', '-shm')]

    def test_rows_only_in_the_wal_are_read(self):
        files = self.make_wal_only([(700000000.0, 700000030.0, 40, 1.1, 0, 0.55, 0, 30.0, 0, 12.0, 0, 0, 1)])
        main = sqlite3.connect(f'file:{files[0]}?immutable=1', uri=True)
        tables = main.execute("SELECT count(*) FROM sqlite_master WHERE name = 'MobilityBoutMetricsHistory'").fetchone()[0]
        main.close()
        self.assertEqual(tables, 0, 'the main file alone holds no bout table')
        _, rows, source = self.run_artifact(files)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][2], 40)
        self.assertEqual(source, files[0])

    def test_paths_match_both_store_locations(self):
        patterns = mod.__artifacts_v2__['locationdWalkingBouts']['paths']
        for folder in ('private/var/mobile/Library/locationd/ColdStorage',
                       'private/var/root/Library/Caches/locationd'):
            for suffix in ('', '-wal', '-shm'):
                path = f'/extraction/{folder}/cold_encryptedB.db{suffix}'
                self.assertEqual(sum(fnmatch.fnmatch(path, p) for p in patterns), 1, path)
        self.assertFalse(any(fnmatch.fnmatch('/extraction/private/var/root/Library/Caches/locationd/'
                                             'cache_encryptedB.db', p) for p in patterns))

    def test_missing_table_gives_no_rows(self):
        files = self.make([], schema='CREATE TABLE TableInfo (TableName TEXT PRIMARY KEY)')
        _, rows, source = self.run_artifact(files)
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
