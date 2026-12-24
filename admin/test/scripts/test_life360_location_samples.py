"""Life360 log line forms, on synthetic log lines (invented times, ocean coordinates)."""
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.life360 import life360LocationSamples, life360MotionActivity


def _run_files(artifact, *files):
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, lines in files:
            path = Path(folder) / name
            path.write_text('\n'.join(lines) + '\n', encoding='utf-8')
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda value: Path(value).name)
        return artifact.__wrapped__(context)[1]


def _run(artifact, name, *lines):
    return _run_files(artifact, (name, lines))


class LogLineFormTests(unittest.TestCase):
    MAIN = 'com.life360.safetymap 2024-01-02--00-00-00-000.log'
    LPSE = 'com.life360.safetymap.sidecar-lpse 2024-01-02--00-00-00-000.log'
    SAMPLE = '10:20:30.500, 12.5, -45.123456, 170.654321, drive'

    def _check(self, rows, context, kind):
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][:9], (
            datetime(2024, 1, 2, 14, 20, 30, 500000, tzinfo=timezone.utc), '-45.123456', '170.654321', '12.5',
            'drive', context, 1, datetime(2024, 1, 2, 14, 20, 31, tzinfo=timezone.utc), kind))

    def test_date_and_time_joined_by_a_space(self):
        rows = _run(life360LocationSamples, self.MAIN,
                    f'2024-01-02 10:20:31.000-0400 Life360[1:2] I | Location | Sending sample: {self.SAMPLE}')
        self._check(rows, 'Sending sample:', 'main')

    def test_date_and_time_joined_by_t(self):
        rows = _run(life360LocationSamples, self.MAIN,
                    f'2024-01-02T10:20:31.000-0400 Life360[1:2] I | Location | Sending sample: {self.SAMPLE}')
        self._check(rows, 'Sending sample:', 'main')

    def test_message_in_double_quotes(self):
        rows = _run(life360LocationSamples, self.LPSE,
                    f'2024-01-02 10:20:31.000-0400 Sidecar-LPSE[1:2] I | "Success location sample result: {self.SAMPLE}"')
        self._check(rows, 'Success location sample result:', 'sidecar-lpse')

    def test_sample_from_before_midnight_on_a_t_line(self):
        rows = _run(life360LocationSamples, self.MAIN,
                    '2024-01-02T00:00:05.000+0200 Life360[1:2] I | Location | Filtered: '
                    '23:59:58.000, 5.0, 1.500000, -30.250000')
        self.assertEqual(rows[0][0], datetime(2024, 1, 1, 21, 59, 58, tzinfo=timezone.utc))

    def test_sample_repeated_days_later_keeps_its_earliest_date(self):
        first = f'2024-01-02T10:20:31.000-0400 Life360[1:2] I | Location | Sending sample: {self.SAMPLE}'
        again = f'2024-01-04T18:00:00.000-0400 Life360[1:2] I | Location | Filtered: {self.SAMPLE}'
        other = '2024-01-04T18:00:01.000-0400 Life360[1:2] I | Location | Filtered: 10:20:30.500, 12.5, -45.123457, 170.654321'
        later = 'com.life360.safetymap 2024-01-04--00-00-00-000.log'
        taken = datetime(2024, 1, 2, 14, 20, 30, 500000, tzinfo=timezone.utc)
        for files in ([(self.MAIN, [first]), (later, [again, other])], [(later, [again, other]), (self.MAIN, [first])]):
            rows = _run_files(life360LocationSamples, *files)
            self.assertEqual([(row[0], row[1], row[7], row[9]) for row in rows], [
                (taken, '-45.123456', datetime(2024, 1, 2, 14, 20, 31, tzinfo=timezone.utc), self.MAIN),
                (taken, '-45.123456', datetime(2024, 1, 4, 22, 0, tzinfo=timezone.utc), later),
                (datetime(2024, 1, 4, 14, 20, 30, 500000, tzinfo=timezone.utc), '-45.123457',
                 datetime(2024, 1, 4, 22, 0, 1, tzinfo=timezone.utc), later)])

    def test_motion_activity_on_a_t_line(self):
        rows = _run(life360MotionActivity, self.MAIN,
                    '2024-01-02T10:20:31.000-0400 Life360[1:2] I | Location | latest activity CMMotionActivity @ 1.5,'
                    '<startDate,2024-01-02 14:20:00 +0000,confidence,2,unknown,0,stationary,1,walking,0,running,0,'
                    'automotive,0,cycling,0>')
        self.assertEqual([(row[0], row[2], row[3]) for row in rows],
                         [(datetime(2024, 1, 2, 14, 20, tzinfo=timezone.utc), 'High', '1')])


if __name__ == '__main__':
    unittest.main()
