"""Control Center Configuration names the stored list each module identifier came from.

The plist is synthetic; its identifiers are invented.
"""
import pathlib
import plistlib
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.artifacts import controlCenter as module  # pylint: disable=wrong-import-position

RELATIVE = 'private/var/mobile/Library/ControlCenter/ModuleConfiguration.plist'
PLIST = {
    'version': 1,
    'module-identifiers': ['com.example.first', 'com.example.second'],
    'userenabled-fixed-module-identifiers': ['com.example.fixed'],
    'disabled-module-identifiers': ['com.example.off'],
}


class ControlCenterTests(unittest.TestCase):

    def test_each_row_names_the_stored_list(self):
        self.addCleanup(Context.clear)
        with tempfile.TemporaryDirectory() as data:
            staged = pathlib.Path(data, RELATIVE)
            staged.parent.mkdir(parents=True)
            staged.write_bytes(plistlib.dumps(PLIST))
            Context.clear()
            Context.set_data_folder(data)
            Context.set_files_found([str(staged)])

            headers, rows, _ = module.controlCenter.__wrapped__(Context)

        self.assertEqual(headers, ('Position', 'Module Identifier', 'Stored List', 'Source File'))
        self.assertEqual([row[:3] for row in rows], [
            ('A-1', 'com.example.first', 'Module Identifiers (in order)'),
            ('A-2', 'com.example.second', 'Module Identifiers (in order)'),
            ('U-1', 'com.example.fixed', 'User Enabled Fixed'),
            ('D-1', 'com.example.off', 'Disabled'),
        ])


if __name__ == '__main__':
    unittest.main()
