"""globalPreferences lists the top-level keys of .GlobalPreferences.plist.

The plists are synthetic, written here, so no value comes from an extraction. The cases are a
plist with text, number, boolean, date, nested and data values (exact rows with the plist
type, sorted by key, long data cut to 64 bytes), and files that are not a dictionary, not a plist or empty (logged and skipped), and the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import pathlib
import plistlib
import shutil
import tempfile
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import globalPreferences as module


class GlobalPreferencesTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _plist(self, folder, content):
        path = self.root / folder / 'mobile' / 'Library' / 'Preferences' / '.GlobalPreferences.plist'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else plistlib.dumps(content, fmt=plistlib.PlistFormat.FMT_BINARY))
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return module.globalPreferences.__wrapped__(context)

    def test_rows_sorted_by_key_with_type_and_value(self):
        path = self._plist('one', {'LDMGlobalEnabled': True, 'AppleLanguages': ['en-GB', 'it-IT'],
                                   'AppleLocale': 'en_GB', 'Short': b'\x01\x02', 'Long': bytes(range(70)),
                                   'Count': 3, 'When': datetime(2024, 5, 6, 7, 8, 9),
                                   'Nested': {'flag': False, 'blob': b'\xff'}})
        headers, rows, source = self._run([path])
        self.assertEqual(headers, ('Key', 'Type', 'Value'))
        self.assertEqual(rows, [('AppleLanguages', 'array', '["en-GB", "it-IT"]'),
                                ('AppleLocale', 'string', 'en_GB'), ('Count', 'integer', '3'),
                                ('LDMGlobalEnabled', 'boolean', 'true'),
                                ('Long', 'data', bytes(range(64)).hex() + '…'),
                                ('Nested', 'dictionary', '{"blob": "ff", "flag": false}'),
                                ('Short', 'data', '0102'),
                                ('When', 'date', '2024-05-06T07:08:09Z')])
        self.assertEqual(source, path)

    def test_a_value_the_reader_could_not_recover_is_typed_none_and_empty(self):
        self.assertEqual(module._type(None), 'none (value not recovered)')  # pylint: disable=protected-access
        self.assertEqual(module._text(None), '')  # pylint: disable=protected-access

    def test_unreadable_files_are_logged_and_skipped(self):
        listed = self._plist('list', ['not', 'a', 'dict'])
        broken = self._plist('broken', b'not a plist')
        empty = self._plist('empty', {})
        good = self._plist('good', {'AppleLocale': 'it_IT'})
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([listed, broken, empty, good])
        self.assertEqual(rows, [('AppleLocale', 'string', 'it_IT')])
        self.assertEqual(source, good)
        self.assertEqual(sum('not read' in str(call) for call in log.call_args_list), 3)

    def test_the_path_patterns(self):
        base = 'x/private/var/mobile/Library/Preferences/'
        for artifact in module.__artifacts_v2__.values():
            self.assertTrue(any(fnmatch.fnmatch(base + '.GlobalPreferences.plist', p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(base + '.GlobalPreferences.decoy', p) for p in artifact['paths']))
            self.assertFalse(any(fnmatch.fnmatch(base + '.GlobalPreferences.plist.bak', p)
                                 for p in artifact['paths']))


if __name__ == '__main__':
    unittest.main()
