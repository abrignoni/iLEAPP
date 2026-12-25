"""iCloud Wi-Fi entries: missing keys, stored False and an unreadable plist (SYNTHETIC plists)."""
import plistlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import iCloudWifi

NETWORK = {'added_at': 'Jan 01 2020 00:00:00', 'BSSID': '00:00:5e:00:53:01', 'SSID_STR': 'Synthetic',
           'added_by': 'Example Phone', 'enabled': False}


def rows_of(*contents):
    with tempfile.TemporaryDirectory() as folder:
        files = []
        for number, content in enumerate(contents):
            path = Path(folder) / str(number) / 'SyncedPreferences' / 'com.apple.wifid.plist'
            path.parent.mkdir(parents=True)
            path.write_bytes(content)
            files.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda value: Path(value).relative_to(folder).as_posix())
        _, rows, source = iCloudWifi.iCloudWifi.__wrapped__(context)
        return rows, source.split('\n')


def plist(entries):
    return plistlib.dumps({'values': {key: {'value': value} for key, value in entries.items()}})


class ICloudWifiEntries(unittest.TestCase):
    def test_a_key_the_entry_does_not_hold_is_blank(self):
        rows, _ = rows_of(plist({'container': {'UserDirected': True}, 'network': {'SSID_STR': 'Synthetic'}}))
        self.assertEqual(rows, [('', 'container', '', '', '', ''), ('', 'network', '', 'Synthetic', '', '')])

    def test_stored_values_are_kept(self):
        rows, _ = rows_of(plist({'network': NETWORK}))
        self.assertEqual(rows, [('Jan 01 2020 00:00:00', 'network', '00:00:5e:00:53:01', 'Synthetic',
                                 'Example Phone', 'False')])

    def test_the_headers_name_the_entry_column(self):
        context = SimpleNamespace(get_files_found=lambda: [], get_relative_path=str)
        headers, _, _ = iCloudWifi.iCloudWifi.__wrapped__(context)
        self.assertEqual(headers, ('added_at (as stored, no zone)', 'Entry Name', 'BSSID', 'SSID', 'Added By',
                                   'Enabled'))

    def test_an_unreadable_plist_does_not_lose_the_other_file(self):
        good = plist({'network': NETWORK})
        bad_date = b'<?xml version="1.0"?><plist><dict><key>a</key><date>not-a-date</date></dict></plist>'
        for bad in (b'bplist00 cut', b'<?xml version="1.0"?><plist><dict>', b'', bad_date,
                    plistlib.dumps([]), plistlib.dumps({'values': []})):
            with mock.patch.object(iCloudWifi, 'logfunc') as log:
                rows, sources = rows_of(bad, good)
            self.assertEqual(len(rows), 1)
            self.assertEqual(sources, ['1/SyncedPreferences/com.apple.wifid.plist'])
            log.assert_called_once()
            self.assertIn('could not read 0/SyncedPreferences/com.apple.wifid.plist', log.call_args.args[0])

    def test_a_plist_with_no_entries_is_still_a_source(self):
        for empty in (plistlib.dumps({}), plist({})):
            self.assertEqual(rows_of(empty), ([], ['0/SyncedPreferences/com.apple.wifid.plist']))


if __name__ == '__main__':
    unittest.main()
