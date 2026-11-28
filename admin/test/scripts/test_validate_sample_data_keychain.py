"""--run compares a value that says "run with --keychain" only when it is given --keychain, which it
passes to the tool, and compares the other values only when it is not. All entries here are made up."""
# pylint: disable=protected-access
import importlib.util
import json
import os
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / 'admin' / 'scripts' / 'validate_sample_data.py'


def _load():
    spec = importlib.util.spec_from_file_location('validate_sample_data_keychain', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class _Report:
    def __init__(self):
        self.errors, self.notes, self.warnings = [], [], []

    def error(self, message):
        self.errors.append(message)

    def note(self, message):
        self.notes.append(message)

    def warn(self, message):
        self.warnings.append(message)


ARTIFACTS = {
    'plain': ('m.py', {'name': 'Plain', 'output_types': 'standard',
                       'sample_data': {'k1': 'iOS 1 | 3 rows'}}),
    'needs': ('m.py', {'name': 'Needs', 'output_types': 'standard',
                       'sample_data': {'k1': 'iOS 1 | 2 rows (run with --keychain)'}}),
    'inner': ('m.py', {'name': 'Inner', 'output_types': 'standard',
                       'sample_data': {'k1': 'iOS 1 | 5 rows (5 recovered; run with --keychain)'}}),
}


class KeychainRunTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vsd = _load()

    def _run(self, produced, keychain):
        report = _Report()
        with tempfile.TemporaryDirectory() as folder:
            source = pathlib.Path(folder) / 'k1.zip'
            source.write_bytes(b'x')
            registry = {'samples': {'k1': {'match': {'zip': 'k1.zip'}}}}
            registry_path = pathlib.Path(folder) / 'samples.json'
            registry_path.write_text(json.dumps(registry))
            calls = []

            def fake(*_args, **kwargs):
                calls.append(kwargs.get('keychain'))
                return produced, None, None
            with patch.object(self.vsd, 'execute_tool', fake), \
                    patch.object(self.vsd, 'read_artifacts', lambda: ARTIFACTS), \
                    patch.object(self.vsd, 'lava_output_predicate', lambda report: None):
                self.vsd.run_corpus(registry, str(registry_path), 'k1', report, keychain=keychain)
        return report, calls

    def test_without_keychain_only_plain_values_are_compared(self):
        report, calls = self._run({'Plain': 3}, None)
        self.assertEqual(calls, [None])
        self.assertEqual(report.errors, [])
        self.assertTrue(any('2 artifact(s) were not compared' in n and 'm.py:needs' in n
                            and 'm.py:inner' in n for n in report.notes), report.notes)

    def test_without_keychain_a_plain_mismatch_is_still_an_error(self):
        report, _ = self._run({'Plain': 1}, None)
        self.assertEqual(len(report.errors), 1)
        self.assertIn('m.py:plain', report.errors[0])

    def test_with_keychain_only_marked_values_are_compared(self):
        report, calls = self._run({'Needs': 2, 'Inner': 4}, '/k/keychain.plist')
        self.assertEqual(calls, ['/k/keychain.plist'])
        self.assertEqual(len(report.errors), 1)
        self.assertIn('m.py:inner', report.errors[0])
        self.assertTrue(any('1 artifact(s) were not compared' in n and 'm.py:plain' in n
                            for n in report.notes), report.notes)

    def test_the_keychain_reaches_the_tool_command(self):
        seen = []

        class _Done:
            returncode = 1
            stdout = ''
            stderr = ''

        def fake_run(command, **_kwargs):
            seen.append(command)
            return _Done()
        with tempfile.TemporaryDirectory() as folder:
            source = pathlib.Path(folder) / 'k1.zip'
            source.write_bytes(b'x')
            with patch.object(self.vsd.subprocess, 'run', fake_run):
                self.vsd.execute_tool(source, 'label', 'k1', _Report(), keychain='/k/keychain.plist')
                self.vsd.execute_tool(source, 'label', 'k1', _Report())
        self.assertEqual(seen[0][-2:], ['--keychain', str(pathlib.Path('/k/keychain.plist').resolve())])
        self.assertNotIn('--keychain', seen[1])

    def test_a_relative_keychain_is_resolved_in_the_callers_folder(self):
        seen = []

        class _Done:
            returncode = 1
            stdout = ''
            stderr = ''

        def fake_run(command, **_kwargs):
            seen.append(command)
            return _Done()
        here = os.getcwd()
        with tempfile.TemporaryDirectory() as folder:
            caller = pathlib.Path(folder).resolve()
            (caller / 'kc.plist').write_bytes(b'x')
            source = caller / 'k1.zip'
            source.write_bytes(b'x')
            os.chdir(caller)
            try:
                with patch.object(self.vsd.subprocess, 'run', fake_run):
                    self.vsd.execute_tool(source, 'label', 'k1', _Report(), keychain='kc.plist')
            finally:
                os.chdir(here)
        self.assertEqual(seen[0][-2:], ['--keychain', str(caller / 'kc.plist')])


if __name__ == '__main__':
    unittest.main()
