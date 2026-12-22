"""test_module_output.py: its loader holds the plugins ileapp looks up by name, whatever module is tested."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import ileapp  # pylint: disable=wrong-import-position
from test_module_output import SingleModuleLoaderWrapper  # pylint: disable=wrong-import-position


class SingleModuleLoaderTests(unittest.TestCase):
    def test_the_plugins_every_run_needs_are_loaded(self):
        loader = SingleModuleLoaderWrapper(ileapp.plugin_loader.PLUGINPATH, 'sms')
        for name in ('last_build', ileapp.CRASH_REPORT_VERSION, 'sms'):
            with self.subTest(name=name):
                self.assertEqual(loader[name].name, name)


if __name__ == '__main__':
    unittest.main()
