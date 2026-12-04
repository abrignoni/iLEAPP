"""deviceName reads lockdownd's data_ark.plist: the device name to the device information and every key as a row.

The plists are synthetic, written here, so no value comes from an extraction. The cases are the path pattern
(fnmatch, with a decoy), a data_ark with the device name, a time key, data, a dictionary and text, a time of 0
(the Unix epoch), an empty plist (no row, still a source), two copies with the same key told apart by Source
File, and files that are not a plist dictionary (logged, no row). Fails on main, which reports no rows.
"""
import fnmatch
import os
import pathlib
import plistlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import deviceName as module

ARK = 'private/var/root/Library/Lockdown/data_ark.plist'


class DeviceNameTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _write(self, image, content):
        path = os.path.join(self.root, image, *ARK.split('/'))
        os.makedirs(os.path.dirname(path))
        with open(path, 'wb') as handle:
            handle.write(content if isinstance(content, bytes) else plistlib.dumps(content))
        return path

    def _run(self, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return module.deviceName.__wrapped__(context)

    def test_the_path_pattern(self):
        pattern = module.__artifacts_v2__['deviceName']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('x/' + ARK, pattern))
        self.assertFalse(fnmatch.fnmatch('x/private/var/root/Library/Lockdown.decoy/data_ark.plist', pattern))
        self.assertFalse(fnmatch.fnmatch('x/private/var/root/Library/Lockdown/data_ark.plist.bak', pattern))

    def test_every_key_is_a_row_and_the_name_goes_to_the_device_information(self):
        ark = self._write('a', {
            '-DeviceName': 'Test Phone',
            'com.apple.mobile.data_sync-TimeIntervalSince1970': 1700000000,
            'com.apple.x-Blob': b'\x0a\x0b',
            'com.apple.x-Accounts': {'b': [1, 2], 'a': True}})
        with mock.patch.object(module, 'device_info') as info:
            headers, rows, source = self._run([ark])
        src = 'a/' + ARK
        self.assertEqual(headers, (('Time', 'datetime'), 'Key', 'Value', 'Source File'))
        self.assertEqual(rows, [
            ('', '-DeviceName', 'Test Phone', src),
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
             'com.apple.mobile.data_sync-TimeIntervalSince1970', '1700000000', src),
            ('', 'com.apple.x-Accounts', '{"a": true, "b": [1, 2]}', src),
            ('', 'com.apple.x-Blob', '0a0b', src),
        ])
        self.assertEqual(source, ark)
        info.assert_called_once_with('Device Information', 'Device Name', 'Test Phone', ark)

    def test_a_time_of_zero_is_the_unix_epoch(self):
        ark = self._write('e', {'-X-TimeIntervalSince1970': 0})
        with mock.patch.object(module, 'device_info'):
            _, rows, _ = self._run([ark])
        self.assertEqual(rows[0][0], datetime(1970, 1, 1, tzinfo=timezone.utc))

    def test_an_empty_plist_gives_no_row_and_stays_a_source(self):
        ark = self._write('f', {})
        with mock.patch.object(module, 'device_info') as info:
            _, rows, source = self._run([ark])
        self.assertEqual((rows, source), ([], ark))
        info.assert_not_called()

    def test_two_copies_are_told_apart_by_source_file(self):
        one = self._write('g', {'-DeviceName': 'One'})
        two = self._write('h', {'-DeviceName': 'Two'})
        with mock.patch.object(module, 'device_info'):
            _, rows, source = self._run([two, one])
        self.assertEqual(rows, [('', '-DeviceName', 'One', 'g/' + ARK), ('', '-DeviceName', 'Two', 'h/' + ARK)])
        self.assertEqual(source.split('\n'), [one, two])

    def test_files_that_are_not_a_plist_dictionary_give_no_row(self):
        bad = self._write('c', b'not a plist')
        listed = self._write('d', plistlib.dumps(['a list']))
        with mock.patch.object(module, 'logfunc') as log, mock.patch.object(module, 'device_info') as info:
            _, rows, source = self._run([bad, listed])
        self.assertEqual(rows, [])
        self.assertNotIn(listed, source)
        info.assert_not_called()
        self.assertTrue(any('d/' + ARK in str(call) for call in log.call_args_list))


if __name__ == '__main__':
    unittest.main()
