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

from leapp_functions.app.artifact_result import ArtifactResult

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


class _Context:
    def __init__(self, root, files):
        self.root, self.files = root, [str(f) for f in files]

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()

    def create_artifact_result(self, headers=None, source_path=None, **_kwargs):
        # No LAVA run is active here, so the result keeps its rows in memory.
        return ArtifactResult(headers=headers, source_path=source_path,
                              source_path_formatter=self.get_relative_path)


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

    def test_app_container_rows(self):
        result = module.appGrouplisting.__wrapped__(_Context(self.root, [self.data, self.bundle]))
        self.assertEqual([tuple(row) for row in result], [
            ('com.example.app', 'Application', 'A1', 'private/var/mobile/Containers/Data/Application',
             'Container metadata plist'),
            ('com.example.app', 'Application', 'B1', 'private/var/containers/Bundle/Application',
             'Container metadata plist')])


if __name__ == '__main__':
    unittest.main()
