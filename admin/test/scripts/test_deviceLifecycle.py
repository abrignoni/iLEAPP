"""deviceLifecycle reads MobileSoftwareUpdate's last_update_result.plist.

The plists are synthetic, written here, so no value comes from an extraction. The cases are the path
pattern (fnmatch, with a decoy), a plist with both dates, one with only the restore date (each row with
its own Source File), and a file that is not a plist (logged, skipped).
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

    def _run(self, function, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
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
            'PreviousUpdateState': 'Finished', 'ota-result': 0, 'BootUUID': 'B-1'})
        restore = self._write('b', 'private/var/MobileSoftwareUpdate/last_update_result.plist', {
            'PreviousRestoreDate': datetime(2023, 1, 1, 0, 0, 0), 'BootUUID': 'B-2'})
        bad = self._write('c', 'private/var/MobileSoftwareUpdate/last_update_result.plist', b'not a plist')
        _, rows, source = self._run(module.softwareUpdateResult, [both, restore, bad])
        plist_a = 'a/private/var/MobileSoftwareUpdate/last_update_result.plist'
        plist_b = 'b/private/var/MobileSoftwareUpdate/last_update_result.plist'
        self.assertEqual(rows, [
            (datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 'Previous restore', 'B-1', 'Finished', '0', plist_a),
            (datetime(2024, 5, 6, 7, 8, 9, tzinfo=timezone.utc), 'Previous update', 'B-1', 'Finished', '0', plist_a),
            (datetime(2023, 1, 1, tzinfo=timezone.utc), 'Previous restore', 'B-2', '', '', plist_b),
        ])
        self.assertEqual(source, '\n'.join([both, restore]))


if __name__ == '__main__':
    unittest.main()
