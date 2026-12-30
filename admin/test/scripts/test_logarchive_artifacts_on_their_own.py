"""One logarchive artifact that raises does not stop the ones after it. Every value is made up."""
import contextlib
import io
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import ileapp  # pylint: disable=wrong-import-position
from leapp_functions.app import run_worker  # pylint: disable=wrong-import-position
from scripts import ilapfuncs, lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position


class LogarchiveArtifacts(unittest.TestCase):
    """The run itself, with a loader that holds made-up artifacts."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for name in ('screen_output_file_path', 'screen_output_file_path_devinfo',
                     'screen_output_file_path_lava_only'):
            self.addCleanup(setattr, ilapfuncs.OutputParameters, name,
                            getattr(ilapfuncs.OutputParameters, name, ''))
        root = pathlib.Path(folder.name)
        self.source = root / 'in'
        self.source.mkdir()
        (self.source / 'log').write_text('x', encoding='utf-8')
        self.out = ilapfuncs.OutputParameters(str(root), 'r')
        self.db_path = pathlib.Path(self.out.output_folder_base, '_lava_artifacts.db')
        Context.set_output_params(self.out)
        lavafuncs.initialize_lava(str(self.source), self.out.output_folder_base, 'fs')
        self.addCleanup(self.close)
        self.ran, self.selected = [], []

    def close(self):
        """Leave no run behind for the next test."""
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = lavafuncs.lava_data = lavafuncs.lava_db_path = None
        Context.clear()

    def table(self, name):
        """An artifact that writes a table of its own with one row."""
        def method(*_args):
            self.ran.append(name)
            lavafuncs.lava_db.execute(f'CREATE TABLE "{name}" (a TEXT)')
            lavafuncs.lava_db.execute(f'INSERT INTO "{name}" VALUES (?)', (name,))
        return method

    def nothing(self, name):
        """An artifact that finds nothing."""
        return lambda *_args: self.ran.append(name)

    def raises(self, name):
        """An artifact that writes a row, then raises."""
        def method(*_args):
            self.ran.append(name)
            lavafuncs.lava_db.execute('INSERT INTO logarchive VALUES (?)', (name,))
            raise ValueError(f'{name} went wrong')
        return method

    def second_connection(self, name):
        """An artifact that writes as the writer thread does, on a connection of its own."""
        def method(*_args):
            db = sqlite3.connect(self.db_path, timeout=0)
            try:
                db.execute('INSERT INTO logarchive VALUES (?)', (name,))
                db.commit()
            finally:
                db.close()
            self.ran.append(name)
        return method

    def run_with(self, **methods):
        """Run logarchive and return (status by artifact, run log)."""
        def plugin(name, module, method):
            return ileapp.plugin_loader.PluginSpec(name, module, 'Unit', ('*/log',), method, {'name': name})

        plugins = [plugin('last_build', 'lastBuild', lambda *_args: None),
                   plugin(ileapp.CRASH_REPORT_VERSION, 'iosVersionDiagnosticReports', lambda *_args: None)]
        plugins += [plugin(name, 'logarchive', method) for name, method in methods.items()]

        class Loader(dict):
            """What crunch_artifacts uses of the PluginLoader."""
            plugins = property(lambda self: self.values())

        loader = Loader((item.name, item) for item in plugins)
        self.selected = [loader['logarchive']]
        log = io.StringIO()
        with contextlib.redirect_stdout(log), mock.patch.object(ileapp.report, 'generate_report'):
            self.assertTrue(ileapp.crunch_artifacts(
                self.selected, 'fs', str(self.source), self.out, False, loader, {}, 'UTC', None))
        return {module['artifact_name']: module['module_status'] for module in lavafuncs.lava_data['modules']
                if module['module_name'] == 'logarchive'}, log.getvalue()

    def test_the_ones_after_a_failure_run_and_each_has_its_own_status(self):
        status, log = self.run_with(
            logarchive=self.table('logarchive'), logarchive_artifacts=self.table('logarchive_artifacts'),
            logarchive_a=self.raises('logarchive_a'), logarchive_b=self.second_connection('logarchive_b'),
            logarchive_c=self.table('logarchive_c'))
        self.assertEqual(self.ran, ['logarchive', 'logarchive_artifacts', 'logarchive_a', 'logarchive_b',
                                    'logarchive_c'])
        self.assertEqual(status, {'logarchive': 'Complete', 'logarchive_artifacts': 'Complete',
                                  'logarchive_a': 'Error', 'logarchive_b': 'Complete', 'logarchive_c': 'Complete'})
        self.assertIn('Reading logarchive_a artifact had errors!\nError was logarchive_a went wrong\n', log)
        self.assertNotIn('Reading logarchive artifact had errors!', log)
        summary = run_worker.run_summary(lavafuncs.lava_data['modules'], self.selected)
        self.assertEqual((summary.with_files, summary.errors), (1, ['logarchive_a']))

    def test_without_the_selected_rows_the_others_are_not_run(self):
        status, log = self.run_with(
            logarchive=self.table('logarchive'), logarchive_artifacts=self.raises('logarchive_artifacts'),
            logarchive_a=self.table('logarchive_a'))
        self.assertEqual(self.ran, ['logarchive', 'logarchive_artifacts'])
        self.assertEqual(status, {'logarchive': 'Complete', 'logarchive_artifacts': 'Error',
                                  'logarchive_a': 'Not run'})
        self.assertIn('Error was logarchive_artifacts went wrong', log)

    def test_nothing_is_run_on_a_table_that_is_not_there(self):
        self.assertEqual(self.run_with(
            logarchive=self.nothing('logarchive'), logarchive_artifacts=self.nothing('logarchive_artifacts'),
            logarchive_a=self.nothing('logarchive_a'))[0], {'logarchive': 'Complete'})
        self.assertEqual(self.ran, ['logarchive'])

    def test_no_selected_rows_is_no_error(self):
        self.assertEqual(self.run_with(
            logarchive=self.table('logarchive'), logarchive_artifacts=self.nothing('logarchive_artifacts'),
            logarchive_a=self.nothing('logarchive_a'))[0],
            {'logarchive': 'Complete', 'logarchive_artifacts': 'Complete'})
        self.assertEqual(self.ran, ['logarchive', 'logarchive_artifacts'])

    def test_an_error_of_logarchive_is_its_own(self):
        self.assertEqual(self.run_with(
            logarchive=self.raises('logarchive'), logarchive_artifacts=self.nothing('logarchive_artifacts'))[0],
            {'logarchive': 'Error'})
        self.assertEqual(self.ran, ['logarchive'])


if __name__ == '__main__':
    unittest.main()
