"""cacheRoutesGmap on constructed files: a bad file is logged and skipped, the good ones keep their rows."""
import plistlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import cacheRoutesGmap

GOOD_NAME = '1600000000000'
EXPECTED_TIME = datetime(2020, 9, 13, 12, 26, 40, tzinfo=timezone.utc)
# A number that no platform can read as a time.
OUT_OF_RANGE_NAME = '9' * 30


def archive(*points):
    objects = ['$null'] + [{'_coordinateLat': lat, '_coordinateLong': lon} for lat, lon in points]
    return plistlib.dumps({'$archiver': 'NSKeyedArchiver', '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


def run(files):
    """files: {name: bytes}. Returns (rows, log lines)."""
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        folder = root / 'Library/Application Support/CachedRoutes'
        folder.mkdir(parents=True)
        paths = []
        for name, content in files.items():
            path = folder / name
            path.write_bytes(content)
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: str(Path(p).relative_to(root)))
        with mock.patch.object(cacheRoutesGmap, 'logfunc') as log:
            _, rows, _ = cacheRoutesGmap.get_cacheRoutesGmap.__wrapped__(context)
        return rows, [call.args[0] for call in log.call_args_list]


class TestCacheRoutesGmapSkips(unittest.TestCase):
    def test_bad_files_are_logged_and_good_rows_survive(self):
        rows, log = run({
            f'{GOOD_NAME}.plist': archive((40.5, -73.25), (40.75, -73.5)),
            '1600000000001.plist': b'<?xml version="1.0"?><plist><dict><key>a</key>',
            'notanumber.plist': archive((1.0, 2.0)),
            '1600000000002.plist': plistlib.dumps({'other': 1}),
            # Well-formed XML that plistlib still rejects, with IndexError and AttributeError.
            '1600000000003.plist': b'<?xml version="1.0"?><plist><key>a</key></plist>',
            '1600000000004.plist': b'<?xml version="1.0"?><plist><date>bad</date></plist>',
        })
        good = f'Library/Application Support/CachedRoutes/{GOOD_NAME}.plist'
        self.assertEqual(rows, [(EXPECTED_TIME, 40.5, -73.25, good), (EXPECTED_TIME, 40.75, -73.5, good)])
        self.assertEqual(len(log), 5)
        self.assertTrue(any('1600000000003.plist' in line for line in log))
        self.assertTrue(any('1600000000004.plist' in line for line in log))
        self.assertTrue(any('1600000000001.plist' in line and 'ExpatError' in line for line in log))
        self.assertTrue(any('notanumber.plist' in line for line in log))
        self.assertTrue(any('1600000000002.plist' in line and '$objects' in line for line in log))

    def test_name_out_of_range_as_a_time_keeps_rows_with_no_time(self):
        rows, log = run({f'{OUT_OF_RANGE_NAME}.plist': archive((10.0, 20.0)),
                         f'{GOOD_NAME}.plist': archive((40.5, -73.25))})
        self.assertEqual(sorted((r[0] is None, r[1], r[2]) for r in rows),
                         [(False, 40.5, -73.25), (True, 10.0, 20.0)])
        self.assertEqual(len(log), 1)
        self.assertIn(OUT_OF_RANGE_NAME, log[0])


if __name__ == '__main__':
    unittest.main()
