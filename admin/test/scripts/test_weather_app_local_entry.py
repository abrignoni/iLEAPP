"""Weather locations: the LocalWeather entry and the times stored for each entry on 2.1 plists."""
import datetime
import inspect
import plistlib
import tempfile
import unittest
from pathlib import Path

from scripts.artifacts import weatherAppLocations as module


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]

UPDATED = datetime.datetime(2023, 1, 2, 3, 4, 5)
OWN = datetime.datetime(2021, 1, 2, 3, 4, 5)
LOCAL = {'Lat': 3.0, 'Lon': 4.0, 'Name': 'L', 'Country': 'C', 'SecondsFromGMT': 0, 'UpateTime': OWN}


def utc(value):
    return value.replace(tzinfo=datetime.timezone.utc)


class WeatherAppLocalEntry(unittest.TestCase):
    def run_module(self, plist):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'group.com.apple.weather.plist'
            path.write_bytes(plistlib.dumps(plist))
            return named(inspect.unwrap(module.weather_app_locations)(Context(root)))

    def test_local_entry_keeps_its_own_time(self):
        rows = self.run_module({'PrefsVersion': '2.1', 'LastUpdated': UPDATED, 'LocalWeather': LOCAL,
                                'LastLocationUpdateTime': 0.0, 'Cities': [{'Lat': 1.0, 'Lon': 2.0, 'Name': 'S'}]})
        self.assertEqual([row['Type'] for row in rows], ['Saved City', 'Local'])
        self.assertEqual([row['Entry Update Time'] for row in rows], ['', utc(OWN)])
        self.assertEqual([row['Plist Last Updated'] for row in rows], [utc(UPDATED)] * 2)
        self.assertEqual([row['Last Location Update'] for row in rows], ['', ''])
        self.assertEqual([row['Latitude'] for row in rows], [1.0, 3.0])

    def test_a_plist_with_only_a_local_entry_gives_its_row(self):
        plist = {'PrefsVersion': '2.1', 'LastUpdated': UPDATED, 'LocalWeather': LOCAL}
        for extra in ({}, {'Cities': []}):
            with self.subTest(extra=extra):
                rows = self.run_module({**plist, **extra})
                self.assertEqual([row['Type'] for row in rows], ['Local'])

    def test_the_first_column_holds_the_time_all_entries_have(self):
        # The timeline is keyed on the first column, and an entry may store no time of its own.
        row, = self.run_module({'PrefsVersion': '2.1', 'LastUpdated': UPDATED, 'Cities': [{'Name': 'S'}]})
        self.assertEqual(next(iter(row.items())), ('Plist Last Updated', utc(UPDATED)))

    def test_last_location_update_is_on_the_local_row_only(self):
        rows = self.run_module({'PrefsVersion': '2.1', 'LocalWeather': LOCAL, 'Cities': [{'Name': 'S'}],
                                'LastLocationUpdateTime': 1600000000.5})
        self.assertEqual(rows[0]['Last Location Update'], '')
        self.assertEqual(rows[1]['Last Location Update'].replace(microsecond=0),
                         datetime.datetime.fromtimestamp(1600000000, tz=datetime.timezone.utc))

    def test_other_versions_without_a_local_entry_keep_their_cities(self):
        city = {key: value for key, value in LOCAL.items() if key != 'UpateTime'}
        rows = self.run_module({'PrefsVersion': '1.0', 'Cities': [city]})
        self.assertEqual([row['Type'] for row in rows], ['Saved City'])
        rows = self.run_module({'PrefsVersion': '1.0', 'Cities': [city], 'LocalWeather': LOCAL})
        self.assertEqual([row['Type'] for row in rows], ['Saved City', 'Local'])


if __name__ == '__main__':
    unittest.main()
