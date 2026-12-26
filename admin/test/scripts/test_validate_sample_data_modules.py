"""--modules limits the parse itself, for --run and --emit, and not only what is reported.
All entries here are made up."""
# pylint: disable=protected-access
import ast
import contextlib
import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
SCRIPT = REPO_ROOT / 'admin' / 'scripts' / 'validate_sample_data.py'


def _load():
    spec = importlib.util.spec_from_file_location('validate_sample_data_modules', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def _info(name, rows):
    return {'name': name, 'output_types': 'standard', 'sample_data': {'k1': f'iOS 1 | {rows} rows'}}


ARTIFACTS = {
    'one': ('a.py', _info('One', 3)),
    'two': ('a.py', _info('Two', 4)),
    'other': ('b.py', _info('Other', 5)),
    'last_build': ('lastBuild.py', _info('iOS Information', 1)),
    'itunes_backup_info': ('iTunesBackupInfo.py', _info('iTunes', 1)),
    'logarchive': ('logarchive.py', _info('logarchive', 9)),
    'logarchive_time_change': ('logarchive.py', _info('Time change', 2)),
    'uncited': ('c.py', {'name': 'Uncited', 'output_types': 'standard'}),
}


class ModulesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.vsd = _load()

    def _with_readers(self, *names):
        return sorted(names + self.vsd.VERSION_READERS)

    def _tool_run(self, produced, extra='', call=None):
        """Run call(source, registry path, report) with the tool itself replaced; the
        profile each command carried is read before the output folder is deleted."""
        profiles = []

        def fake(command, **_kwargs):
            names = None
            if '-m' in command:
                profile = json.loads(pathlib.Path(command[command.index('-m') + 1])
                                     .read_text(encoding='utf-8'))
                self.assertEqual((profile['leapp'], profile['format_version']), ('ileapp', 1))
                names = profile['plugins']
            profiles.append(names)
            out = pathlib.Path(command[command.index('-o') + 1]) / 'validate_run'
            out.mkdir()
            (out / '_lava_data.lava').write_text(json.dumps({'artifacts': {'c': [
                {'name': name, 'record_count': count} for name, count in produced.items()]}}))
            return subprocess.CompletedProcess(command, 0, extra + self.vsd.COMPLETION_MARKER, '')

        report = self.vsd.Report()
        printed = io.StringIO()
        with tempfile.TemporaryDirectory() as folder:
            source = pathlib.Path(folder) / 'k1.zip'
            source.write_bytes(b'x')
            registry = pathlib.Path(folder) / 'samples.json'
            registry.write_text(json.dumps({'samples': {'k1': {'match': {'zip': 'k1.zip'}}}}))
            with patch.object(self.vsd.subprocess, 'run', fake), \
                    patch.object(self.vsd.tempfile, 'tempdir', folder), \
                    patch.object(self.vsd, 'read_artifacts', lambda: ARTIFACTS), \
                    patch.object(self.vsd, 'lava_output_predicate', lambda _report: None), \
                    contextlib.redirect_stdout(printed):
                call(source, registry, report)
        return profiles, report, printed.getvalue()

    def _run_corpus(self, produced, modules, extra=''):
        return self._tool_run(produced, extra, lambda _source, registry, report: self.vsd.run_corpus(
            json.loads(registry.read_text()), str(registry), 'k1', report, modules=modules))

    def test_run_with_modules_runs_and_compares_only_those(self):
        profiles, report, _ = self._run_corpus({'One': 3, 'Two': 1}, ['a.py'])
        self.assertEqual(profiles, [self._with_readers('one', 'two')])
        self.assertEqual(len(report.errors), 1, report.errors)
        self.assertIn('a.py:two', report.errors[0])

    def test_run_without_modules_runs_every_artifact(self):
        profiles, report, _ = self._run_corpus({'One': 3, 'Two': 4}, None)
        self.assertEqual(profiles, [None])
        self.assertTrue(any('b.py:other' in error for error in report.errors))

    def test_run_stops_before_the_parse_when_nothing_is_recorded(self):
        profiles, report, _ = self._run_corpus({}, ['c.py'])
        self.assertEqual(profiles, [])
        self.assertEqual(len(report.errors), 1)

    def test_an_artifact_the_tool_does_not_have_is_an_error(self):
        warning = 'Warning: the profile names 1 artifact(s) this version does not have: two\n'
        _, report, _ = self._run_corpus({'One': 3, 'Two': 4}, ['a.py'], warning)
        self.assertEqual(len(report.errors), 1)
        self.assertIn('did not run every artifact', report.errors[0])

    def test_emit_runs_only_the_named_module(self):
        profiles, report, printed = self._tool_run(
            {'Other': 5}, call=lambda source, _registry, report: self.vsd.emit_counts(
                source, 'k1', 'b', ARTIFACTS, report))
        self.assertEqual(profiles, [self._with_readers('other')])
        self.assertEqual(report.errors, [])
        self.assertIn('"k1": "5 rows"', printed)

    def test_names_the_tool_handles_itself_stay_out_of_the_profile(self):
        names = self.vsd.profile_names
        self.assertEqual(names(['logarchive.py'], ARTIFACTS), self._with_readers('logarchive'))
        self.assertEqual(names(['b.py', 'lastBuild.py', 'iTunesBackupInfo.py'], ARTIFACTS),
                         self._with_readers('other'))
        self.assertIsNone(names(['lastBuild.py'], ARTIFACTS))

    def test_unknown_or_empty_module_names_are_refused(self):
        for value in ('nope', ' , '):
            report = self.vsd.Report()
            self.assertEqual(self.vsd.named_modules(value, {'a.py'}, report), [])
            self.assertEqual(len(report.errors), 1)

    def test_emit_rejects_empty_modules_without_checking_branch_changes(self):
        for value in ('', ' , '):
            report = self.vsd.Report()
            with patch.object(
                self.vsd,
                'changed_artifact_modules',
                side_effect=AssertionError('should not inspect branch changes'),
            ):
                picked = self.vsd.resolve_emit_modules(value, ARTIFACTS, report)
            self.assertEqual(picked, {})
            self.assertEqual(len(report.errors), 1, report.errors)
            self.assertIn('it is empty', report.errors[0])

    def test_emit_uses_changed_modules_when_modules_is_omitted(self):
        report = self.vsd.Report()
        with patch.object(self.vsd, 'changed_artifact_modules', return_value=['b.py']):
            picked = self.vsd.resolve_emit_modules(None, ARTIFACTS, report)
        self.assertEqual(picked, {'b.py': [('other', ARTIFACTS['other'][1])]})
        self.assertEqual(report.errors, [])

    def test_every_artifact_that_sets_the_ios_version_runs(self):
        tree = ast.parse((REPO_ROOT / 'ileapp.py').read_text(encoding='utf-8'))
        readers = next(ast.literal_eval(node.value) for node in tree.body
                       if isinstance(node, ast.Assign) and node.targets[0].id == 'VERSION_READERS')
        self.assertEqual(self.vsd.VERSION_READERS, readers)
        setters = {path.name for path in self.vsd.ARTIFACTS_DIR.glob('*.py')
                   if 'iOS.set_version(' in path.read_text(encoding='utf-8')}
        covered = {module for key, (module, _) in self.vsd.read_artifacts().items()
                   if key in self.vsd.VERSION_READERS + self.vsd.ALWAYS_RUN}
        self.assertEqual(setters, covered | set(self.vsd.ALWAYS_RUN_MODULES))

    def test_the_names_handled_apart_exist(self):
        artifacts = self.vsd.read_artifacts()
        keys = set(artifacts)
        self.assertLessEqual(set(self.vsd.ALWAYS_RUN) | {'logarchive'}, keys)
        self.assertLessEqual(set(self.vsd.ALWAYS_RUN_MODULES),
                             {module for module, _ in artifacts.values()})


if __name__ == '__main__':
    unittest.main()
