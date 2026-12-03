"""Lockdownd Events labels an upgrade line whichever lockdownd function wrote it.

The log is synthetic, written to a temporary folder. The path patterns are checked with fnmatch
against a real path and a decoy.
"""
import fnmatch
import os
import shutil
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import lockdownEvents as module

LOG = (
    "01/02/24 03:04:05.123456 pid=51 roll_keys: Detected upgrade (old: 20F66 new: 21B80)\n"
    "02/03/24 04:05:06.000001 pid=52 perform_migration: Detected upgrade (old: 21B80 new: 21E219)\n"
    "03/04/24 05:06:07.5 pid=53 perform_migration: Detected upgrade from (NULL) to 21E219\n"
    "04/05/24 06:07:08.25 pid=54 main: Starting Up\n"
    "05/06/24 07:08:09.1 pid=55 some other line\n"
)


class LockdownEventsTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        self.log = os.path.join(self.root, 'lockdownd.log')
        with open(self.log, 'w', encoding='utf-8') as fh:
            fh.write(LOG)

    def test_upgrade_lines_from_either_function(self):
        context = SimpleNamespace(get_files_found=lambda: [self.log], get_relative_path=lambda p: os.path.relpath(p, self.root).replace(os.sep, '/'))
        _, rows, source = module.lockdownEvents.__wrapped__(context)
        self.assertEqual([(row[1], row[2], row[4]) for row in rows], [
            ('Upgrade detected by lockdownd', 51, 1),
            ('Upgrade detected by lockdownd', 52, 2),
            ('Upgrade detected by lockdownd, from (NULL)', 53, 3),
            ('Lockdownd startup', 54, 4),
        ])
        self.assertEqual(rows[1][0], '02/03/24 04:05:06.000001')
        self.assertEqual(source, 'lockdownd.log')

    def test_the_path_patterns(self):
        patterns = module.__artifacts_v2__['lockdownEvents']['paths']
        for real in ('x/private/var/logs/lockdownd.log', 'x/private/var/logs/lockdownd.log.1'):
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), real)
            decoy = real.replace('/logs/', '/logs.decoy/')
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), decoy)

    def test_author_keeps_the_original_credit(self):
        self.assertEqual(module.__artifacts_v2__['lockdownEvents']['author'],
                         '@AlexisBrignoni, Codex, @G33KF, Claude')


if __name__ == '__main__':
    unittest.main()
