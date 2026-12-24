"""Stopwatch records in each state, using invented plists."""
import datetime
import os
import plistlib
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import appleStopwatch as module

NEW = {'MTStopwatchIdentifier': 'EXAMPLE', 'MTStopwatchCurrentInterval': 0.0, 'MTStopwatchLaps': [],
       'MTStopwatchOffset': 0.0, 'MTStopwatchPreviousLapsTotalInterval': 0.0, 'MTStopwatchState': 0}


class AppleStopwatchTests(unittest.TestCase):

    def _run(self, **changes):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'com.apple.mobiletimerd.plist')
            with open(path, 'wb') as handle:
                plistlib.dump({'MTStopwatches': {'MTStopwatches': [{'$MTStopwatch': {**NEW, **changes}}]}},
                              handle, fmt=plistlib.PlistFormat.FMT_BINARY)
            headers, rows, _ = module.stopwatch.__wrapped__(SimpleNamespace(get_files_found=lambda: [path]))
        self.assertEqual(headers[0], ('Start Date', 'datetime'))
        self.assertTrue(all(len(row) == len(headers) for row in rows))
        return rows

    def test_a_new_stopwatch_has_no_lap_row(self):
        self.assertEqual(self._run(), [('', 0, '0:00:00', '', '')])

    def test_a_running_stopwatch_shows_its_start_date(self):
        rows = self._run(MTStopwatchState=2, MTStopwatchCurrentInterval=5.0,
                         MTStopwatchStartDate=datetime.datetime(2024, 1, 2, 3, 4, 5))
        self.assertEqual(rows, [
            (datetime.datetime(2024, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc), 2, '0:00:05', '', ''),
            ('', '', '', 'Lap 1', '0:00:05'),
        ])

    def test_a_paused_stopwatch_keeps_its_laps(self):
        rows = self._run(MTStopwatchState=1, MTStopwatchCurrentInterval=0.0, MTStopwatchLaps=[60.0, 30.0])
        self.assertEqual(rows, [
            ('', 1, '0:01:30', '', ''),
            ('', '', '', 'Lap 3', '0:00:00'),
            ('', '', '', 'Lap 2', '0:00:30'),
            ('', '', '', 'Lap 1', '0:01:00'),
        ])


if __name__ == '__main__':
    unittest.main()
