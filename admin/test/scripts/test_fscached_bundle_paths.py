"""Bundle Name (inferred) comes from the path inside the evidence, not the examiner's folders."""
# pylint: disable=protected-access
import plistlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import fsCachedData as module  # noqa: E402
from scripts.context import Context  # noqa: E402

APPLICATION = 'private/var/mobile/Containers/Data/Application/GUID-A'
APP_GROUP = 'private/var/mobile/Containers/Shared/AppGroup/GUID-G'


class BundlePaths(unittest.TestCase):

    def setUp(self):
        self.addCleanup(setattr, Context, '_data_folder', Context._data_folder)

    def names(self, *report_folder):
        """Bundle names for one file per rule, staged below the given report folder."""
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        data = Path(scratch.name, *report_folder, 'data')
        for container, stem in ((APPLICATION, 'com.example.app'), (APP_GROUP, 'group.example')):
            preferences = data / container / 'Library/Preferences'
            preferences.mkdir(parents=True)
            (preferences / f'{stem}.plist').write_bytes(plistlib.dumps({}))
        Context.set_data_folder(str(data))
        found = {}
        for rule, path in (
                ('caches', f'{APPLICATION}/Library/Caches/com.example.cache/fsCachedData/1'),
                ('support', f'{APPLICATION}/Library/Application Support/fsCachedData/2'),
                ('group', f'{APP_GROUP}/Library/fsCachedData/3'),
                ('none', 'private/var/mobile/Library/Mail/fsCachedData/4')):
            staged = str(data / path)
            # Empty maps make the container rules read the staged Preferences folder.
            found[rule] = module.extract_bundle_name(
                staged, module._evidence_path(Context, staged), {}, {})
        return found

    def test_the_report_folder_does_not_change_the_names(self):
        expected = {'caches': 'com.example.cache', 'support': 'com.example.app',
                    'group': 'group.example', 'none': ''}
        self.assertEqual(self.names('report'), expected)
        for folder in ('Caches', 'AppGroup', 'Application'):
            with self.subTest(folder=folder):
                self.assertEqual(self.names(folder, 'case', 'report'), expected)


if __name__ == '__main__':
    unittest.main()
