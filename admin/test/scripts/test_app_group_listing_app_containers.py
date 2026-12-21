"""Bundle ID by Container lists the app data and app bundle containers from their metadata plists.

The plists copy the keys and value types of the .com.apple.mobile_container_manager.metadata.plist files of
the public iphone11_ios17 image (a Data/Application and a Bundle/Application container); every value is
invented.
"""
import fnmatch
import plistlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import appGrouplisting as module

META = '.com.apple.mobile_container_manager.metadata.plist'
DATA = {'MCMMetadataActiveDPClass': 0, 'MCMMetadataContentClass': 2, 'MCMMetadataIdentifier': 'com.example.app',
        'MCMMetadataInfo': {'com.apple.MobileInstallation.ContentProtectionClass': 3},
        'MCMMetadataSchemaVersion': 1, 'MCMMetadataUUID': '11111111-2222-3333-4444-555555555555',
        'MCMMetadataUserIdentity': {'personaUniqueString': 'AAAAAAAA-BBBB-CCCC-DDDD-EEEEEEEEEEEE',
                                    'posixGID': 501, 'posixUID': 501, 'type': 0, 'version': '2'},
        'MCMMetadataVersion': 6}
BUNDLE = {'MCMMetadataActiveDPClass': 0, 'MCMMetadataContentClass': 1, 'MCMMetadataIdentifier': 'com.example.app',
          'MCMMetadataInfo': {'StaticDiskUsage': 1024, 'com.apple.MobileInstallation.BundleMaxLinkedSDKVersion': 1,
                             'com.apple.MobileInstallation.ContentProtectionClass': 3},
          'MCMMetadataSchemaVersion': 0, 'MCMMetadataUUID': '66666666-7777-8888-9999-000000000000',
          'MCMMetadataVersion': 6}


class AppContainersTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.data = self.write('private/var/mobile/Containers/Data/Application/A1', DATA)
        self.bundle = self.write('private/var/containers/Bundle/Application/B1', BUNDLE)

    def write(self, container, plist):
        path = self.root / container / META
        path.parent.mkdir(parents=True)
        path.write_bytes(plistlib.dumps(plist))
        return path

    def test_the_path_patterns(self):
        paths = module.__artifacts_v2__['appGrouplisting']['paths']
        for found in (self.data, self.bundle):
            self.assertTrue(any(fnmatch.fnmatchcase(found.as_posix(), p) for p in paths), found)
        decoy = self.root / 'private/var/mobile/Containers/Data/InternalDaemon/D1' / META
        self.assertFalse(any(fnmatch.fnmatchcase(decoy.as_posix(), p) for p in paths))

    def rows(self, *files):
        result = mock.Mock()
        context = mock.Mock()
        context.get_files_found.return_value = [str(path) for path in files]
        context.get_relative_path.side_effect = lambda path: Path(path).relative_to(self.root).as_posix()
        context.create_artifact_result.return_value = result
        module.appGrouplisting.__wrapped__(context)
        headers = context.create_artifact_result.call_args.kwargs['headers']
        self.assertEqual(headers, ('Bundle ID', 'Parent Bundle ID', 'Type', 'Directory GUID', 'Path',
                                   'Identifier Source'))
        return [call.args[0] for call in result.add_row.call_args_list]

    def test_a_row_for_each_container(self):
        self.assertEqual(self.rows(self.data, self.bundle), [
            ('com.example.app', '', 'Application', 'A1',
             'private/var/mobile/Containers/Data/Application', 'Container metadata plist'),
            ('com.example.app', '', 'Application', 'B1',
             'private/var/containers/Bundle/Application', 'Container metadata plist')])

    def test_a_plist_without_an_identifier_keeps_the_other_rows(self):
        unnamed = {key: value for key, value in DATA.items() if key != 'MCMMetadataIdentifier'}
        other = self.write('private/var/mobile/Containers/Data/Application/A2', unnamed)
        rows = self.rows(other, self.bundle)
        self.assertEqual([row[0] for row in rows], ['', 'com.example.app'])

    def test_a_plugin_reports_the_parent_its_plist_records(self):
        info = {'com.apple.MobileInstallation.ParentBundleID': 'com.example.app'}
        plugin = dict(DATA, MCMMetadataIdentifier='com.example.app.share', MCMMetadataInfo=info)
        orphan = dict(plugin, MCMMetadataInfo={})
        no_info = {key: value for key, value in plugin.items() if key != 'MCMMetadataInfo'}
        folder = 'private/var/mobile/Containers/Data/PluginKitPlugin/'
        rows = self.rows(self.write(folder + 'P1', plugin), self.write(folder + 'P2', orphan),
                         self.write(folder + 'P3', no_info))
        self.assertEqual([row[:3] for row in rows],
                         [('com.example.app.share', 'com.example.app', 'PluginKitPlugin'),
                          ('com.example.app.share', '', 'PluginKitPlugin'),
                          ('com.example.app.share', '', 'PluginKitPlugin')])


if __name__ == '__main__':
    unittest.main()
