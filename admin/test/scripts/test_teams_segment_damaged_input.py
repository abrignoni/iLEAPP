"""SYNTHETIC checks that one damaged file does not cost the Microsoft Teams DriveIQ rows of another."""
from datetime import datetime, timezone
import fnmatch
import inspect
import json
from pathlib import Path
import plistlib
import tempfile
import unittest
from unittest.mock import patch

from scripts.artifacts import teamsSegment

_TEAMS = 'com.microsoft.skype.teams'
_APPS = 'private/var/mobile/Containers/Data/Application'
_MARKER = '.com.apple.mobile_container_manager.metadata.plist'
_ARTIFACTS = ('teamsSegmentLocations', 'teamsSegmentMotion', 'teamsSegmentTimezone', 'teamsSegmentPower',
              'teamsSegmentStateChange')
_RECORDS = (
    ['2026-01-02T03:04:06.500Z', 'location',
     {'sourceTimestamp': '2026-01-02T03:04:05.250Z', 'longitude': 1.5, 'latitude': 2.5, 'speed': 3.5,
      'altitude': 4.5, 'verticalAccuracy': 5.5, 'horizontalAccuracy': 6.5}],
    ['2026-01-02T03:04:07.500Z', 'motion', {'activity': 1, 'activityName': 'synthetic'}],
    ['2026-01-02T03:04:08.500Z', 'timeCheck', {'timezone': 'Etc/UTC', 'offset': 0, 'reason': 'synthetic'}],
    ['2026-01-02T03:04:09.500Z', 'power', {'isPluggedIn': True, 'batteryLevel': 0.5}],
    ['2026-01-02T03:04:10.500Z', 'stateChange', {'initialState': 'synthetic'}],
)
_LINES = [json.dumps(record).encode('utf-8') for record in _RECORDS]


class _Context:
    def __init__(self, root, patterns):
        self.root = Path(root)
        self.files = sorted(str(path) for path in self.root.rglob('*') if path.is_file()
                            and any(fnmatch.fnmatchcase(str(path), pattern) for pattern in patterns))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def _container(root, name, marker, lines=None):
    folder = Path(root) / _APPS / name
    folder.mkdir(parents=True)
    (folder / _MARKER).write_bytes(marker)
    if lines is not None:
        segment = folder / 'Library/DriveIQ/segments/current/synthetic.log'
        segment.parent.mkdir(parents=True)
        segment.write_bytes(b'\n'.join(lines) + b'\n')


def _run(root):
    """{artifact: rows} for every artifact of the module, and the messages it logged."""
    rows, logged = {}, []
    with patch.object(teamsSegment, 'logfunc', logged.append):
        for name in _ARTIFACTS:
            context = _Context(root, teamsSegment.__artifacts_v2__[name]['paths'])
            rows[name] = inspect.unwrap(getattr(teamsSegment, name))(context)[1]
    return rows, logged


class DamagedInput(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        self.teams = plistlib.dumps({'MCMMetadataIdentifier': _TEAMS})

    def _assert_one_row_each(self, rows):
        self.assertEqual({name: len(found) for name, found in rows.items()}, dict.fromkeys(_ARTIFACTS, 1))

    def test_a_location_row_holds_both_of_its_times(self):
        _container(self.root, 'AAAA', self.teams, _LINES)
        context = _Context(self.root, teamsSegment.__artifacts_v2__['teamsSegmentLocations']['paths'])
        headers, rows, _ = inspect.unwrap(teamsSegment.teamsSegmentLocations)(context)
        self.assertEqual(headers[:2], (('Timestamp', 'datetime'), ('Record Time', 'datetime')))
        self.assertEqual([len(row) for row in rows], [len(headers)])
        self.assertEqual(rows[0][:4], (datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
                                       datetime(2026, 1, 2, 3, 4, 6, tzinfo=timezone.utc), 1.5, 2.5))

    def test_malformed_plist_of_another_app_keeps_the_teams_rows(self):
        other = plistlib.dumps({'MCMMetadataIdentifier': 'com.example.other'})
        damaged = {
            'cut short': other[:len(other) // 2],
            'unknown encoding': other.replace(b'encoding="UTF-8"', b'encoding="ZZZ-8"'),
        }
        for number, (label, marker) in enumerate(damaged.items()):
            with self.subTest(label):
                root = Path(self.root) / str(number)
                _container(root, 'AAAA', marker)
                _container(root, 'BBBB', self.teams, _LINES)
                rows, logged = _run(root)
                self._assert_one_row_each(rows)
                self.assertTrue(any(f'{_APPS}/AAAA/{_MARKER}' in line for line in logged))
                self.assertFalse(any(str(root) in line for line in logged))

    def test_malformed_plist_of_its_own_container_is_skipped_and_named(self):
        _container(self.root, 'AAAA', self.teams[:len(self.teams) // 2], _LINES)
        _container(self.root, 'BBBB', self.teams, _LINES)
        rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertTrue(any('skipped' in line and 'AAAA/Library/DriveIQ' in line
                            and 'could not be read' in line for line in logged))
        self.assertFalse(any('None' in line for line in logged))

    def test_absent_plist_is_logged_as_an_identifier_that_could_not_be_read(self):
        _container(self.root, 'AAAA', self.teams, _LINES)
        (Path(self.root) / _APPS / 'AAAA' / _MARKER).unlink()
        rows, logged = _run(self.root)
        self.assertEqual(set(map(len, rows.values())), {0})
        self.assertTrue(any('could not be read' in line for line in logged))
        self.assertFalse(any('None' in line for line in logged))

    def test_json_that_is_not_a_usable_record_costs_only_itself(self):
        unusable = [b'5', b'null', b'{"a": 1, "b": 2, "c": 3}', b'[]', b'["2026-01-02T03:04:05.000Z"]']
        for record in _RECORDS:
            unusable += [json.dumps([record[0], record[1], payload]).encode('utf-8') for payload in (None, 'x', [1])]
            unusable.append(json.dumps(record[:2]).encode('utf-8'))
        for number, line in enumerate(unusable):
            with self.subTest(line):
                root = Path(self.root) / str(number)
                _container(root, 'AAAA', self.teams, [_LINES[0], line] + _LINES[1:])
                rows, logged = _run(root)
                self._assert_one_row_each(rows)
                self.assertTrue(any('skipped 1 line(s)' in entry for entry in logged))

    def test_record_types_that_are_not_reported_are_not_counted_as_skipped(self):
        other = [b'["2026-01-02T03:04:05.000Z", "stay"]', b'["2026-01-02T03:04:05.000Z", "alarm", {"id": 1}]']
        _container(self.root, 'AAAA', self.teams, _LINES + other)
        rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertEqual(logged, [])

    def test_segment_file_that_cannot_be_opened_is_named_without_the_local_path(self):
        _container(self.root, 'AAAA', self.teams, _LINES)
        _container(self.root, 'BBBB', self.teams, _LINES)
        real_open = open

        def fails_on_a(path, *args, **kwargs):
            if 'AAAA/Library/DriveIQ' in str(path).replace('\\', '/'):
                raise PermissionError(13, 'synthetic', str(path))
            return real_open(path, *args, **kwargs)

        with patch('builtins.open', fails_on_a):
            rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertTrue(any('could not read' in line and 'AAAA/Library/DriveIQ' in line for line in logged))
        self.assertFalse(any(self.root in line for line in logged))

    def test_line_that_is_not_utf8_costs_only_itself(self):
        _container(self.root, 'AAAA', self.teams, [_LINES[0], b'["2026-01-02T03:04:05.000Z", "\xff'] + _LINES[1:])
        rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertTrue(any('skipped 1 line(s)' in line for line in logged))

    def test_line_that_is_not_json_is_counted_in_the_log(self):
        _container(self.root, 'AAAA', self.teams, _LINES + [_LINES[0][:20]])
        rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertTrue(any('skipped 1 line(s)' in line for line in logged))

    def test_lines_ended_by_a_carriage_return_are_read(self):
        _container(self.root, 'AAAA', self.teams, [b'\r'.join(_LINES)])
        rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertEqual(logged, [])

    def test_undamaged_input_logs_nothing(self):
        _container(self.root, 'AAAA', self.teams, _LINES)
        rows, logged = _run(self.root)
        self._assert_one_row_each(rows)
        self.assertEqual(logged, [])


if __name__ == '__main__':
    unittest.main()
