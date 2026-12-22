"""Bundle Name (inferred) comes from the path inside the evidence, not the examiner's folders."""
# pylint: disable=protected-access
import plistlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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

    def indexed_names(self, *report_folder):
        """Bundle names from a run of the artifact over containers that each hold a plist."""
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        data = Path(scratch.name, *report_folder, 'data')
        files = []
        for number, container, plist, bundle_id in (
                ('1', 'Data/Application/GUID-A', 'settings-a', 'com.example.one'),
                ('2', 'Data/Application/GUID-B', 'settings-b', 'com.example.two'),
                ('3', 'Shared/AppGroup/GUID-C', 'sub/group.example.three', 'not.used'),
                ('4', 'Shared/AppGroup/GUID-D', 'sub/group.example.four', 'not.used')):
            library = data / 'private/var/mobile/Containers' / container / 'Library'
            for path, content in (
                    (library / 'Preferences' / f'{plist}.plist',
                     plistlib.dumps({'CFBundleIdentifier': bundle_id})),
                    (library / 'Application Support/fsCachedData' / number, b'x')):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
                files.append(str(path))
        Context.set_data_folder(str(data))
        context = mock.Mock()
        context.get_files_found.return_value = files
        context.get_relative_path = Context.get_relative_path
        context.get_seeker.return_value.file_infos = {}
        with mock.patch.object(module, 'check_in_media', return_value=''):
            module.fsCachedData.__wrapped__(context)
        headers = context.create_artifact_result.call_args.kwargs['headers']
        rows = [call.args[0] for call in
                context.create_artifact_result.return_value.add_row.call_args_list]
        name, bundle = headers.index('Filename'), headers.index('Bundle Name (inferred)')
        return {row[name]: row[bundle] for row in rows}

    def test_each_container_is_named_from_its_own_plist(self):
        # The Application names are only inside the plists, and the AppGroup plists sit one
        # folder below Preferences, so the fallback that lists that folder finds neither.
        expected = {'1': 'com.example.one', '2': 'com.example.two',
                    '3': 'group.example.three', '4': 'group.example.four'}
        for folder in ('report', 'Application', 'AppGroup'):
            with self.subTest(folder=folder):
                self.assertEqual(self.indexed_names(folder, 'case', 'report'), expected)


if __name__ == '__main__':
    unittest.main()
