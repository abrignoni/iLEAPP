"""Keyboard Input Contexts reports only a language in Keyboard Language, and reads app extensions too.

Every identifier and value here is made up for the test.
"""
import os
import pathlib
import plistlib
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import keyboardInputContexts as module  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir  # pylint: disable=wrong-import-position

ARCHIVED_MODE = plistlib.dumps({
    '$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': plistlib.UID(1)},
    '$objects': ['$null',
                 {'$class': plistlib.UID(4), 'identifier': plistlib.UID(2),
                  'primaryLanguage': plistlib.UID(3)},
                 'pt_BR@sw=QWERTY;hw=Automatic', 'pt-BR',
                 {'$classname': 'UIKeyboardInputMode',
                  '$classes': ['UIKeyboardInputMode', 'NSObject']}]},
    fmt=plistlib.PlistFormat.FMT_BINARY)


class KeyboardLanguageTest(unittest.TestCase):
    def run_on(self, content):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'mobile', 'Library', 'Preferences',
                                'UITextInputContextIdentifiers.plist')
            os.makedirs(os.path.dirname(path))
            with open(path, 'wb') as file:
                plistlib.dump(content, file, fmt=plistlib.PlistFormat.FMT_BINARY)
            with mock.patch.object(module, 'logfunc', create=True) as log:
                headers, rows, _ = module.keyboardInputContexts.__wrapped__(SimpleNamespace(
                    get_files_found=lambda: [path],
                    get_relative_path=lambda p: os.path.relpath(p, folder)))
        self.assertEqual(len(rows), len({key.removesuffix('_SETTIME') for key in content}))
        at = headers.index('Keyboard Language')
        return {row[2]: (row[0], row[at]) for row in rows}, log.call_args_list

    def test_text_and_archived_input_mode_are_languages(self):
        rows, logged = self.run_on({'ID_CK_synthetic1': 'pt_BR',
                                    'ID_CK_synthetic1_SETTIME': datetime(2020, 1, 2, 3, 4, 5),
                                    'ID_synthetic2': ARCHIVED_MODE,
                                    'ID_synthetic3_SETTIME': datetime(2020, 1, 2, 3, 4, 6)})
        self.assertEqual(rows, {
            'CK_synthetic1': (datetime(2020, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 'pt_BR'),
            'synthetic2': ('', 'pt-BR'),
            'synthetic3': (datetime(2020, 1, 2, 3, 4, 6, tzinfo=timezone.utc), '')})
        self.assertEqual(logged, [])

    def test_a_date_is_not_a_language_and_its_row_is_kept(self):
        rows, logged = self.run_on({'ID_CK_synthetic4': datetime(2020, 1, 2, 3, 4, 5)})
        self.assertEqual(rows, {'CK_synthetic4': ('', '')})
        self.assertEqual(len(logged), 1)


class ExtensionContainerTest(unittest.TestCase):
    def test_a_copy_in_an_extension_container_is_a_row_with_its_own_bundle_id(self):
        containers = (('Application', 'APP-UUID', 'com.example.app', 'en_US'),
                      ('PluginKitPlugin', 'EXTENSION-UUID', 'com.example.app.extension', ARCHIVED_MODE))
        with tempfile.TemporaryDirectory() as folder, tempfile.TemporaryDirectory() as staged:
            for kind, uuid, bundle_id, language in containers:
                root = os.path.join(folder, 'mobile', 'Containers', 'Data', kind, uuid)
                os.makedirs(os.path.join(root, 'Library', 'Preferences'))
                for name, content in (
                        ('.com.apple.mobile_container_manager.metadata.plist', {'MCMMetadataIdentifier': bundle_id}),
                        ('Library/Preferences/UITextInputContextIdentifiers.plist', {'ID_12345': language})):
                    with open(os.path.join(root, name), 'wb') as file:
                        plistlib.dump(content, file, fmt=plistlib.PlistFormat.FMT_BINARY)
            seeker = FileSeekerDir(folder, staged)
            files = []
            for pattern in module.__artifacts_v2__['keyboardInputContexts']['paths']:
                files.extend(seeker.search(pattern))
            headers, rows, source = module.keyboardInputContexts.__wrapped__(SimpleNamespace(
                get_files_found=lambda: files,
                get_relative_path=lambda p: os.path.relpath(p, staged)))
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(source.splitlines()), 2)
        columns = [headers.index(name) for name in
                   ('App Bundle ID', 'Input Context', 'Keyboard Language', 'App Container ID')]
        self.assertEqual(sorted(tuple(row[at] for at in columns) for row in rows), [
            ('com.example.app', '12345', 'en_US', 'APP-UUID'),
            ('com.example.app.extension', '12345', 'pt-BR', 'EXTENSION-UUID')])


if __name__ == '__main__':
    unittest.main()
