"""timezoneSet reports the timezoneset key under its stored name.

The plists are synthetic, written here, so no value comes from an extraction.
"""
import os
import plistlib
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import timezoneSet as module


class TimezoneSetTests(unittest.TestCase):

    def _rows(self, content):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, 'com.apple.preferences.datetime.plist')
            with open(path, 'wb') as handle:
                handle.write(plistlib.dumps(content))
            with mock.patch.object(module, 'device_info'):
                headers, rows, _ = module.timezone_set.__wrapped__(
                    SimpleNamespace(get_files_found=lambda: [path]))
        self.assertEqual(headers, ('Key', 'Value'))
        return rows

    def test_key_holds_the_stored_key_name(self):
        self.assertEqual(self._rows({'timezoneset': True, 'other': 1}), [('timezoneset', 'True')])

    def test_no_row_without_the_key(self):
        self.assertEqual(self._rows({'other': 1}), [])


if __name__ == '__main__':
    unittest.main()
