"""run_unit_tests.py runs every test file once and fails when any of them does."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_unit_tests  # noqa: E402  pylint: disable=wrong-import-position

PASSING = 'import unittest\n\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        pass\n'


class RunnerTests(unittest.TestCase):

    def run_with(self, files):
        """(exit status, output) of the runner in a checkout that holds only these test files."""
        with tempfile.TemporaryDirectory() as root:
            scripts = Path(root) / 'admin' / 'test' / 'scripts'
            scripts.mkdir(parents=True)
            shutil.copy(run_unit_tests.__file__, scripts)
            for name, text in files.items():
                (scripts / name).write_text(text, encoding='utf-8')
            done = subprocess.run([sys.executable, str(scripts / 'run_unit_tests.py'), '--jobs', '2'],
                                  cwd=root, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, text=True, check=False)
        return done.returncode, done.stdout

    def test_every_file_is_in_exactly_one_batch(self):
        names = [f'test_{number}.py' for number in range(30)]
        dealt = run_unit_tests.batches(names, 12)
        self.assertEqual([len(batch) for batch in dealt], [12, 12, 6])
        self.assertEqual([name for batch in dealt for name in batch], names)

    def test_passing_files_are_all_counted(self):
        status, output = self.run_with({f'test_{number}.py': PASSING for number in range(15)})
        self.assertEqual(status, 0, output)
        self.assertIn('Ran 15 tests (0 skipped) from 15 files', output)
        self.assertIn('2 of 2 batches passed', output)

    def test_one_failure_fails_the_run_and_is_shown(self):
        status, output = self.run_with({'test_a.py': PASSING,
                                        'test_b.py': PASSING.replace('pass\n', 'self.fail("planted")\n')})
        self.assertEqual(status, 1)
        self.assertIn('planted', output)

    def test_a_file_that_cannot_be_imported_fails_the_run(self):
        status, output = self.run_with({'test_a.py': PASSING, 'test_b.py': 'import no_such_module_here\n'})
        self.assertEqual(status, 1)
        self.assertIn('no_such_module_here', output)

    def test_a_process_that_dies_fails_the_run(self):
        status, output = self.run_with({'test_a.py': 'import os\nos._exit(0)\n'})
        self.assertEqual(status, 1, output)

    def test_modules_in_the_checkout_root_can_be_imported(self):
        status, output = self.run_with({'test_a.py': 'import admin.test.scripts.run_unit_tests\n' + PASSING})
        self.assertEqual(status, 0, output)
        self.assertIn('Ran 1 tests (0 skipped) from 1 files', output)

    def test_a_helper_named_like_a_test_does_not_fail_the_run(self):
        status, output = self.run_with({'test_a.py': PASSING, 'test_helper.py': 'VALUE = 1\n'})
        self.assertEqual(status, 0, output)
        self.assertIn('Ran 1 tests (0 skipped) from 2 files', output)

    def test_skipped_tests_are_counted(self):
        skipping = PASSING.replace('pass\n', 'self.skipTest("planted")\n')
        status, output = self.run_with({'test_a.py': PASSING, 'test_b.py': skipping})
        self.assertEqual(status, 0, output)
        self.assertIn('Ran 2 tests (1 skipped) from 2 files', output)


if __name__ == '__main__':
    unittest.main()
