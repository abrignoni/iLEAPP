"""The locationd and routined plists of LSC: both locationd files, dates and bytes (SYNTHETIC plists)."""
import datetime
import plistlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import locServicesconfig

MOBILE = 'private/var/mobile/Library/Preferences/com.apple.locationd.plist'
ROOT = 'private/var/root/Library/Preferences/com.apple.locationd.plist'
ROUTINED = 'private/var/mobile/Library/Preferences/com.apple.routined.plist'


def run(function, files):
    with tempfile.TemporaryDirectory() as folder:
        found = []
        for name, content in files:
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content if isinstance(content, bytes)
                             else plistlib.dumps(content, fmt=plistlib.PlistFormat.FMT_BINARY))
            found.append(str(path))
        context = SimpleNamespace(
            get_files_found=lambda: found,
            get_relative_path=lambda value: Path(value).relative_to(folder).as_posix())
        _, rows, source = function.__wrapped__(context)
        return rows, [Path(line).as_posix().split(f'{Path(folder).name}/')[-1] for line in source.split('\n') if line]


class LocationdTest(unittest.TestCase):
    def test_both_files_are_reported_with_the_mobile_one_first(self):
        mobile, root = (MOBILE, {'SyntheticCount': 7}), (ROOT, {'SyntheticStart': 12})
        for files in ([mobile, root], [root, mobile]):
            with self.subTest(first=files[0][0]):
                rows, sources = run(locServicesconfig.locServicesConfigLocationd, files)
                self.assertEqual(rows, [(7, 'SyntheticCount'), (12, 'SyntheticStart')])
                self.assertEqual(sources, [MOBILE, ROOT])

    def test_the_mobile_one_is_first_when_private_var_is_the_input_folder(self):
        root, mobile = (path.removeprefix('private/var/') for path in (ROOT, MOBILE))
        _, sources = run(locServicesconfig.locServicesConfigLocationd,
                         [(root, {'SyntheticStart': 12}), (mobile, {'SyntheticCount': 7})])
        self.assertEqual(sources, [mobile, root])

    def test_an_unreadable_file_does_not_lose_the_other(self):
        rows, sources = run(locServicesconfig.locServicesConfigLocationd,
                            [(MOBILE, b'not a plist'), (ROOT, {'SyntheticStart': 12})])
        self.assertEqual(rows, [(12, 'SyntheticStart')])
        self.assertEqual(sources, [ROOT])

    def test_bytes_inside_a_dictionary_are_hex(self):
        rows, _ = run(locServicesconfig.locServicesConfigLocationd, [(ROOT, {'Synthetic': {'a': b'\x01\xff'}})])
        self.assertEqual(rows, [('{"a": "01ff"}', 'Synthetic')])


class RoutinedTest(unittest.TestCase):
    def test_one_date_out_of_range_does_not_lose_the_other_keys(self):
        when = datetime.datetime(2026, 3, 1, 12, 0, 0)
        data = plistlib.dumps({'SyntheticCount': 7, 'SyntheticDate': when}, fmt=plistlib.PlistFormat.FMT_BINARY)
        stored = plistlib.dumps(when, fmt=plistlib.PlistFormat.FMT_BINARY)[8:17]
        self.assertEqual(data.count(stored), 1)
        data = data.replace(stored, b'\x33' + b'\x7f\xef' + b'\xff' * 6)
        rows, _ = run(locServicesconfig.locServicesConfigRoutined, [(ROUTINED, data)])
        self.assertEqual(rows, [(7, 'SyntheticCount'), (None, 'SyntheticDate')])


if __name__ == '__main__':
    unittest.main()
