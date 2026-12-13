"""Preferences PList reports the names the plist holds and skips, with a log line, the ones it lacks.

The plists are synthetic, written to a temporary folder. The path patterns are checked with
fnmatch against a real path and a decoy.
"""
import fnmatch
import os
import plistlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import preferencesPlist as module


class PreferencesPlistTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)

    def run_on(self, content):
        path = os.path.join(self.root, 'preferences.plist')
        with open(path, 'wb') as fh:
            plistlib.dump(content, fh)
        context = SimpleNamespace(get_files_found=lambda: [path],
                                  get_relative_path=lambda p: os.path.relpath(p, self.root).replace(os.sep, '/'))
        with mock.patch.object(module, 'device_info') as info, mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = module.preferencesPlist.__wrapped__(context)
        return rows, info, log

    def test_every_name_present(self):
        rows, info, log = self.run_on({
            'Model': 'iPhone0,0',
            'System': {'Network': {'HostNames': {'LocalHostName': 'Test-iPhone'}},
                       'System': {'ComputerName': 'Test iPhone', 'HostName': 'test-host'}},
        })
        self.assertEqual(rows, [('Model', 'iPhone0,0'), ('Local Host Name', 'Test-iPhone'),
                                ('Device/Computer Name', 'Test iPhone'), ('Host Name', 'test-host')])
        self.assertEqual(info.call_count, 4)
        log.assert_not_called()

    def test_missing_keys_give_no_row_and_a_log_line(self):
        rows, info, log = self.run_on({'System': {'System': {'ComputerName': 'Test iPhone'}}})
        self.assertEqual(rows, [('Device/Computer Name', 'Test iPhone')])
        self.assertEqual(info.call_count, 1)
        self.assertEqual([call.args[0] for call in log.call_args_list], [
            'preferences.plist holds no Model: no Model row',
            'preferences.plist holds no System/Network/HostNames/LocalHostName: no Local Host Name row',
            'preferences.plist holds no System/System/HostName: no Host Name row',
        ])

    def test_the_path_patterns(self):
        patterns = module.__artifacts_v2__['preferencesPlist']['paths']
        real = 'x/private/var/preferences/SystemConfiguration/preferences.plist'
        decoy = real + '.decoy'
        self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns))
        self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns))

    def test_author_keeps_the_original_credit(self):
        self.assertEqual(module.__artifacts_v2__['preferencesPlist']['author'], '@AlexisBrignoni, @G33KF, Claude')


if __name__ == '__main__':
    unittest.main()
