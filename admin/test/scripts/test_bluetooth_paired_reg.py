"""The Bluetooth device plist values are reported as stored. The entries are synthetic."""
from pathlib import Path
import plistlib
import tempfile
import unittest

from scripts.artifacts import bluetoothPairedReg as module


class Context:
    def __init__(self, root, files):
        self.root = Path(root)
        self.files = list(map(str, files))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)) if path else ''


class BluetoothPairedRegTest(unittest.TestCase):
    def test_values_are_reported_as_stored(self):
        entries = {'00:00:00:00:00:01': {'LastSeenTime': 1600000000, 'Name': 'n', 'UserNameKey': 'u',
                                         'DefaultName': 'd', 'DeviceIdProduct': 7,
                                         'DeviceIdVendor': 5, 'DeviceIdVendorSource': 2},
                   '00:00:00:00:00:02': {'ServiceA2DP': 1}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'com.apple.MobileBluetooth.devices.plist'
            path.write_bytes(plistlib.dumps(entries, sort_keys=False))

            headers, rows, source = module.get_bluetoothPairedReg.__wrapped__(Context(folder, [path]))

        self.assertEqual(headers, ('LastSeenTime (as stored)', 'MAC Address', 'UserNameKey', 'Name',
                                   'Device Vendor ID', 'Device Vendor ID Source', 'Device Product ID',
                                   'Default Name', 'Source File'))
        self.assertEqual(rows, [(1600000000, '00:00:00:00:00:01', 'u', 'n', 5, 2, 7, 'd', path.name),
                                ('', '00:00:00:00:00:02', '', '', '', '', '', '', path.name)])
        self.assertIs(type(rows[0][0]), int)
        self.assertEqual(source, str(path))

    def test_no_timeline_output(self):
        """The first column is not a time in UTC, and the timeline is keyed on the first column."""
        output_types = module.__artifacts_v2__['get_bluetoothPairedReg']['output_types']
        self.assertEqual(sorted(output_types), ['html', 'lava', 'tsv'])


if __name__ == '__main__':
    unittest.main()
