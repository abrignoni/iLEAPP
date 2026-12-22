"""Apple Watch Apps: both layouts of the app list, on made-up files."""
import os
import plistlib
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import appleWatchApps as parser

_APPS = {'com.example.watch': {'applicationName': 'Example', 'bundleShortVersion': '1.2', 'bundleVersion': '34',
                               'companionAppBundleID': 'com.example', 'teamID': 'TEAM',
                               'storeMetadata': {'purchaseDate': '2020-01-02T03:04:05Z', 'appleID': 'user@example.com'}},
         'com.apple.NanoAlarm': {'applicationName': 'Alarms', 'storeMetadata': ''}}


class AppleWatchApps(unittest.TestCase):

    def _run(self, content, name='ACXRemoteAppList.plist'):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'private/var/mobile/Library/DeviceRegistry/WATCH-1/AppConduit', name)
            os.makedirs(os.path.dirname(path))
            with open(path, 'wb') as handle:
                plistlib.dump(content, handle)
            context = SimpleNamespace(get_files_found=lambda: [path],
                                      get_relative_path=lambda p: os.path.relpath(p, folder))
            headers, rows, source = parser.get_appleWatchApps.__wrapped__(context)
            self.assertEqual(source, path if not name.startswith('._') else '')
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_one_row_per_app(self):
        second, first = self._run({'appList': _APPS, 'lastSequenceNumber': 3})
        self.assertEqual(first, {
            'App Name': 'Example', 'Bundle ID': 'com.example.watch', 'Version': '1.2', 'Build': '34',
            'Companion App Bundle ID': 'com.example',
            'App Purchase Date': datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 'Account Apple ID': 'user@example.com',
            'Developer Team ID': 'TEAM', 'Device Registry ID': 'WATCH-1'})
        self.assertEqual((second['App Name'], second['Version']), ('Alarms', ''))

    def test_a_purchase_date_in_another_form_is_kept_as_stored(self):
        rows = self._run({'appList': {'a': {'storeMetadata': {'purchaseDate': 'soon'}}}})
        self.assertEqual(rows[0]['App Purchase Date'], 'soon')

    def test_the_older_layout_archived_inside_the_file(self):
        archived = plistlib.dumps([{'appList': _APPS}, 1, 2])
        rows = self._run({'AppListData': archived}, 'com.apple.AppConduit.ACXRemoteAppList.plist')
        self.assertEqual([row['App Name'] for row in rows], ['Alarms', 'Example'])

    def test_entries_and_files_that_cannot_be_read_are_logged(self):
        with mock.patch.object(parser, 'logfunc') as log:
            self.assertEqual(self._run({'appList': {'com.example.watch': 'text'}}), [])
            self.assertEqual(self._run({'other': 1}), [])
        self.assertEqual(log.call_count, 2)

    def test_a_macos_sidecar_file_is_skipped(self):
        self.assertEqual(self._run({'appList': _APPS}, '._ACXRemoteAppList.plist'), [])


if __name__ == '__main__':
    unittest.main()
