"""deviceName reads private/var/root/Library/Lockdown/data_ark.plist: the device name to the device information
and every key that answers an examiner question as a row.

The plists are synthetic, written here, so no value comes from an extraction. The cases are a data_ark with the
device name, a time key (shown as stored), data, a dictionary, text and a bookkeeping key (not reported), two
copies of the file, and an empty plist and files that are not a plist dictionary (logged, no row, not a source).
"""
import datetime
import json
import os
import pathlib
import plistlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import deviceName as module
from scripts.ilapfuncs import check_output_types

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

    def test_keys_are_rows_and_the_name_goes_to_the_device_information(self):
        ark = self._write('a', {
            '-DeviceName': 'Test Phone',
            '-BootSessionID': 'not reported',
            'com.apple.mobile.data_sync-TimeIntervalSince1970': 1700000000,
            'com.apple.x-Blob': b'\x0a\x0b',
            'com.apple.x-Accounts': {'b': [1, 2], 'a': True}})
        with mock.patch.object(module, 'device_info') as info:
            headers, rows, source = self._run([ark])
        self.assertEqual(headers, ('Plist Key', 'Recorded Value'))
        self.assertEqual(rows, [
            ('-DeviceName', 'Test Phone'),
            ('com.apple.mobile.data_sync-TimeIntervalSince1970', '1700000000'),
            ('com.apple.x-Accounts', '{"a": true, "b": [1, 2]}'),
            ('com.apple.x-Blob', '0a0b'),
        ])
        self.assertEqual(source, ark)
        info.assert_called_once_with('Device Information', 'Device Name', 'Test Phone', ark)

    def test_dates_and_nested_values_in_xml_and_binary(self):
        for image, fmt in (('xml', plistlib.PlistFormat.FMT_XML), ('binary', plistlib.PlistFormat.FMT_BINARY)):
            with self.subTest(image=image):
                date = datetime.datetime(2025, 3, 4, 12, 30, 15, 125000 if fmt == plistlib.PlistFormat.FMT_BINARY else 0)
                utc = date.isoformat() + '+00:00'
                ark = self._write(image, plistlib.dumps({
                    'Date': date,
                    'Values': [float('nan'), {'bounds': [float('-inf'), float('inf')]}],
                    'Details': {'items': [date, b'\x01\xff', 3.5, False]},
                    'com.apple.mobile.data_sync-TimeIntervalSince1970': 1700000000,
                }, fmt=fmt))
                _, rows, _ = self._run([ark])
                values = dict(rows)
                self.assertEqual(json.loads(values['Values'], parse_constant=self.fail),
                                 ['NaN', {'bounds': ['-Infinity', 'Infinity']}])
                self.assertEqual(json.loads(values['Details'], parse_constant=self.fail),
                                 {'items': [utc, '01ff', 3.5, False]})
                self.assertEqual(values['Date'], utc)
                self.assertEqual(values['com.apple.mobile.data_sync-TimeIntervalSince1970'], '1700000000')

    def test_date_is_utc_but_numeric_time_is_shown_as_stored(self):
        ark = self._write('c', {'Date': datetime.datetime(2025, 3, 4, 12, 30, 15),
                                'com.apple.mobile.data_sync-TimeIntervalSince1970': 1700000000})
        _, rows, _ = self._run([ark])
        self.assertEqual(rows, [('Date', '2025-03-04T12:30:15+00:00'),
                                ('com.apple.mobile.data_sync-TimeIntervalSince1970', '1700000000')])

    def test_unreadable_value_does_not_hide_other_keys_or_files(self):
        first = os.path.join(self.root, 'a', ARK)
        second = os.path.join(self.root, 'b', ARK)
        shared = [1]
        circular = []
        circular.append(circular)
        plists = [{'Bad': circular, 'Next': [shared, shared]}, {'Other': 'also kept'}]
        with mock.patch.object(module, 'get_plist_file_content', side_effect=plists), \
                mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([second, first])
        self.assertEqual(rows, [('Bad', '[unreadable]'), ('Next', '[[1], [1]]'), ('Other', 'also kept')])
        self.assertEqual(source.split('\n'), [first, second])
        self.assertTrue(any(f'a/{ARK}' in str(call) and 'Bad' in str(call) for call in log.call_args_list))

    def test_undated_keys_stay_out_of_the_timeline(self):
        output_types = module.__artifacts_v2__['deviceName']['output_types']
        self.assertFalse(check_output_types('timeline', output_types))
        for export in ('html', 'tsv', 'lava'):
            self.assertTrue(check_output_types(export, output_types))

    def test_two_copies_are_both_read_and_listed(self):
        one = self._write('g', {'-DeviceName': 'One'})
        two = self._write('h', {'-DeviceName': 'Two'})
        with mock.patch.object(module, 'device_info'):
            _, rows, source = self._run([two, one])
        self.assertEqual(rows, [('-DeviceName', 'One'), ('-DeviceName', 'Two')])
        self.assertEqual(source.split('\n'), [one, two])

    def test_empty_and_unreadable_files_give_no_row_and_are_logged(self):
        empty = self._write('f', {})
        bad = self._write('c', b'not a plist')
        listed = self._write('d', plistlib.dumps(['a list']))
        with mock.patch.object(module, 'logfunc') as log, mock.patch.object(module, 'device_info') as info:
            _, rows, source = self._run([empty, bad, listed])
        self.assertEqual((rows, source), ([], ''))
        info.assert_not_called()
        for image in ('f', 'c', 'd'):
            self.assertTrue(any(f'{image}/{ARK}' in str(call) for call in log.call_args_list), image)


if __name__ == '__main__':
    unittest.main()
