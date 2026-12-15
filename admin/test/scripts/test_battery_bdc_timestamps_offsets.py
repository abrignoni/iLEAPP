"""BDC_Timestamps times convert from their own UTC offset, and the stored text is kept."""
import csv
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import batteryBDC


class BatteryBDCTimestampsOffsetTest(unittest.TestCase):
    def test_positive_and_negative_offsets(self):
        header = ['reference_system_time', 'set_system_time',
                  'reference_rtc_ticks', 'current_rtc_ticks']
        row = ['2024-03-01 10:00:00 +0530', '2024-03-01 10:00:00 -0700', '11', '22']
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'BDC_Timestamps_control.csv'
            with path.open('w', encoding='utf-8', newline='') as stream:
                csv.writer(stream).writerows([header, row])
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda value: Path(value).name)
            headers, rows, _ = batteryBDC.battery_bdc_timestamps.__wrapped__(context)
        self.assertEqual(len(headers), 7)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], datetime(2024, 3, 1, 4, 30, tzinfo=timezone.utc))
        self.assertEqual(rows[0][1], datetime(2024, 3, 1, 17, 0, tzinfo=timezone.utc))
        self.assertEqual(rows[0][2:6], tuple(row))
        self.assertEqual(len(rows[0]), len(headers))

    def test_text_without_a_time_is_blank(self):
        self.assertEqual(batteryBDC._bdc_time('not a time'), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
