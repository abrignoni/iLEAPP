"""deviceLifecycle reads MobileSoftwareUpdate's last_update_result.plist.

The plists are synthetic, written here, so no value comes from an extraction. The cases are the path
pattern (fnmatch, with a decoy), a plist with both dates, one with only the restore date, empty and
unrelated dictionaries, and a file that is not a plist (logged, skipped).
"""
import fnmatch
import os
import plistlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import deviceLifecycle as module


class DeviceLifecycleTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _write(self, image, relative, content):
        path = os.path.join(self.root, image, *relative.split('/'))
        os.makedirs(os.path.dirname(path))
        with open(path, 'wb') as handle:
            handle.write(content if isinstance(content, bytes) else plistlib.dumps(content))
        return path

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)
        return function.__wrapped__(context)

    def test_the_path_pattern(self):
        pattern = module.__artifacts_v2__['softwareUpdateResult']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('x/private/var/MobileSoftwareUpdate/last_update_result.plist', pattern))
        self.assertFalse(fnmatch.fnmatch('x/private/var/MobileSoftwareUpdate/last_update_result.plist.bak', pattern))
        self.assertFalse(fnmatch.fnmatch('x/private/var/MobileSoftwareUpdate/other_result.plist', pattern))

    def test_update_and_restore_dates(self):
        both = self._write('a', 'private/var/MobileSoftwareUpdate/last_update_result.plist', {
            'PreviousRestoreDate': datetime(2024, 1, 2, 3, 4, 5),
            'PreviousUpdateDate': datetime(2024, 5, 6, 7, 8, 9),
            'PreviousUpdateState': 0, 'ota-result': 'Example', 'BootUUID': 'B-1'})
        restore = self._write('b', 'private/var/MobileSoftwareUpdate/last_update_result.plist', {
            'PreviousRestoreDate': datetime(2023, 1, 1, 0, 0, 0), 'BootUUID': 'B-2'})
        headers, rows, source = self._run(module.softwareUpdateResult, [both, restore])
        self.assertEqual(headers, (('Time', 'datetime'), 'Event', 'Boot UUID', 'Update State (as stored)',
                                   'OTA Result (as stored)'))
        self.assertEqual(rows, [
            (datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 'Previous restore', 'B-1', '0', 'Example'),
            (datetime(2024, 5, 6, 7, 8, 9, tzinfo=timezone.utc), 'Previous update', 'B-1', '0', 'Example'),
            (datetime(2023, 1, 1, tzinfo=timezone.utc), 'Previous restore', 'B-2', '', ''),
        ])
        self.assertEqual(source, '\n'.join([both, restore]))

    def test_only_sources_with_dates_contribute_and_invalid_files_are_logged(self):
        path = 'private/var/MobileSoftwareUpdate/last_update_result.plist'
        valid = self._write('a', path, {'PreviousRestoreDate': datetime(2024, 1, 1)})
        unrelated = self._write('b', path, {'BootUUID': 'B-3'})
        empty = self._write('c', path, {})
        bad = self._write('d', path, b'not a plist')
        with patch('scripts.ilapfuncs.logfunc') as log:
            _, rows, source = self._run(module.softwareUpdateResult, [valid, unrelated, empty, bad])
        self.assertTrue(any(bad in arg for call in log.call_args_list for arg in call.args if isinstance(arg, str)))
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, valid)

    def test_unexpected_date_type_is_logged_and_valid_date_is_kept(self):
        plist = self._write('e', 'private/var/MobileSoftwareUpdate/last_update_result.plist', {
            'PreviousRestoreDate': datetime(2024, 1, 2, 3, 4, 5),
            'PreviousUpdateDate': '2024-05-06',
            'BootUUID': 'B-9',
        })
        with patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.softwareUpdateResult, [plist])
        self.assertEqual(rows, [
            (datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 'Previous restore', 'B-9', '', ''),
        ])
        self.assertEqual(source, plist)
        self.assertTrue(any(
            self._rel(plist) in arg and 'PreviousUpdateDate' in arg
            for call in log.call_args_list
            for arg in call.args
            if isinstance(arg, str)
        ))


if __name__ == '__main__':
    unittest.main()
