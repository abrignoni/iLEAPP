"""mobileActivationLogs: every upgrade line shape becomes a row with the exact Event text.

SYNTHETIC input only: a mobileactivationd.log written here with made-up builds and versions.
The artifact runs on it through its own wrapper, with a minimal context.

Control: the same log read with the pattern used before #3214 reports only the bare
build-to-build line with both builds filled, so the other three shapes are lost.
"""
import re
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import mobileActivationLogs as mal

PREFIX = 'Mon Mar  2 10:{:02d}:00 2026 [101] <notice> (0x1a2b) MA: perform_data_migration: '
STARTUP = ('Mon Mar  2 10:59:00 2026 [101] <notice> (0x1a2b) MA: main: '
           '____________________ Mobile Activation Startup _____________________')
SHAPES = (
    'Upgrade from 99A100 (99.0) to 99B200 (99.1) detected.',
    'Upgrade from  () to 99B200 (99.1) detected.',
    'Upgrade from 99A100 to 99B200 detected.',
    'Upgrade from  to 99B200 detected.',
)
OLD_UPGRADE_RE = re.compile(r'((.*)(Upgrade\s+from\s+[\w]+\s+to\s+[\w]+\s+detected\.$))')


def run(log):
    root = log.parent
    context = SimpleNamespace(get_files_found=lambda: [str(log)],
                              get_relative_path=lambda p: str(Path(p).relative_to(root)))
    return mal.mobileActivationLogs.__wrapped__(context)


class TestUpgradeLineShapes(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.log = Path(self.tmp.name) / 'mobileactivationd.log'
        lines = [PREFIX.format(minute) + shape for minute, shape in enumerate(SHAPES)]
        lines.append(STARTUP)
        self.log.write_text('\n'.join(lines) + '\n', encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def test_each_shape_is_a_row_with_the_text_from_upgrade_to_detected(self):
        headers, rows, source = run(self.log)
        self.assertEqual(headers, ('Timestamp (no zone recorded)', 'Event', 'Log Name'))
        self.assertEqual(source, 'mobileactivationd.log')
        upgrades = [row for row in rows if row[1].startswith('Upgrade')]
        self.assertEqual([row[1] for row in upgrades], list(SHAPES))
        self.assertEqual([row[0] for row in upgrades],
                         [f'2026-03-02 10:{minute:02d}:00' for minute in range(len(SHAPES))])
        self.assertEqual({row[2] for row in rows}, {'mobileactivationd.log'})
        self.assertIn(('2026-03-02 10:59:00', 'Mobile Activation Startup at line: 5',
                       'mobileactivationd.log'), rows)

    def test_control_the_old_pattern_loses_three_shapes(self):
        with mock.patch.object(mal, '_UPGRADE_RE', OLD_UPGRADE_RE):
            _, rows, _ = run(self.log)
        upgrades = [row for row in rows if 'Upgrade' in row[1]]
        self.assertEqual(len(upgrades), 1)
        self.assertNotEqual([row[1] for row in upgrades], list(SHAPES))


if __name__ == '__main__':
    unittest.main()
