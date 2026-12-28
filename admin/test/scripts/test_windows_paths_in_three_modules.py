"""Focus modes, user settings and the Find My caches find their files under Windows paths too."""
# pylint: disable=protected-access
import io
import plistlib
import sys
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import findMyCaches, focusModes, sdl_user_settings  # noqa: E402

ROOTS = {'Windows': ('\\\\?\\C:\\out\\data\\', '\\'), 'macOS and Linux': ('/out/data/', '/')}


def staged(root, separator, evidence_path):
    return root + evidence_path.replace('/', separator)


class FilesByName(unittest.TestCase):
    def check(self, module, folder, name):
        for system, (root, separator) in ROOTS.items():
            with self.subTest(system):
                wanted = staged(root, separator, f'{folder}/{name}')
                context = mock.Mock(get_files_found=lambda w=wanted, r=root, s=separator: [
                    w, staged(r, s, f'{folder}/Other{name}'), staged(r, s, f'{name}/other.json')])
                self.assertEqual(module._files(context, name), [wanted])

    def test_focus_modes(self):
        self.check(focusModes, 'private/var/mobile/Library/DoNotDisturb/DB', 'ModeConfigurations.json')

    def test_find_my(self):
        self.check(findMyCaches, 'private/var/mobile/Library/Caches/com.apple.findmy.fmipcore', 'Devices.data')


class UserSettings(unittest.TestCase):
    def read(self, relative):
        data = plistlib.dumps({'restrictedBool': {}})
        context = mock.Mock(get_relative_path=lambda path: path)
        with mock.patch.object(sdl_user_settings, 'get_sysdiagnose_files',
                               return_value=[(io.BytesIO(data), relative)]):
            return [rel for _plist, rel, _source in sdl_user_settings._settings(context)]

    def test_the_live_and_shared_copies_are_read(self):
        for path in ('private/var/mobile/Library/ConfigurationProfiles/UserSettings.plist',
                     'logs/MCState/Shared/UserSettings.plist'):
            for relative in (path, path.replace('/', '\\')):
                with self.subTest(relative):
                    self.assertEqual(self.read(relative), [relative])

    def test_a_copy_inside_an_archive_is_read(self):
        relative = 'logs\\sysdiagnose_1.tar.gz >> sysdiagnose_1/logs/MCState/Shared/UserSettings.plist'
        self.assertEqual(self.read(relative), [relative])

    def test_the_user_copies_are_still_skipped(self):
        for path in ('private/var/mobile/Library/UserConfigurationProfiles/UserSettings.plist',
                     'logs/MCState/User/UserSettings.plist'):
            for relative in (path, path.replace('/', '\\')):
                with self.subTest(relative):
                    self.assertEqual(self.read(relative), [])
        # Its archive can sit under a folder named Shared
        relative = 'Containers/Shared/a_sysdiagnose.tar.gz >> a_sysdiagnose/logs/MCState/User/UserSettings.plist'
        self.assertEqual(self.read(relative), [])


if __name__ == '__main__':
    unittest.main()
