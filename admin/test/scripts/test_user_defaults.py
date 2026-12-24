"""Preference dates that datetime cannot hold, using invented plists."""
import datetime
import os
import plistlib
import struct
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import userDefaults as module

STORED = datetime.datetime(2024, 1, 2, 3, 4, 5)
SECONDS = (STORED - datetime.datetime(2001, 1, 1)).total_seconds()
OUT_OF_RANGE = 'date out of range: -63114076800 seconds from 2001-01-01 UTC'


class UserDefaultsTests(unittest.TestCase):

    def _run(self, blob):
        with tempfile.TemporaryDirectory() as folder:
            container = os.path.join(folder, 'Containers', 'Data', 'Application', 'EXAMPLE-ID')
            os.makedirs(os.path.join(container, 'Library', 'Preferences'))
            metadata = os.path.join(container, '.com.apple.mobile_container_manager.metadata.plist')
            with open(metadata, 'wb') as handle:
                plistlib.dump({'MCMMetadataIdentifier': 'com.example.app'}, handle)
            path = os.path.join(container, 'Library', 'Preferences', 'com.example.app.plist')
            with open(path, 'wb') as handle:
                handle.write(blob)
            rows = []
            result = SimpleNamespace(add_row=rows.append, set_source_path=lambda source: None)
            module.user_defaults.__wrapped__(SimpleNamespace(
                get_files_found=lambda: [metadata, path],
                get_relative_path=os.path.basename,
                create_artifact_result=lambda headers: result))
        return {row[2]: row[3] for row in rows}

    def test_an_out_of_range_date_keeps_its_stored_seconds(self):
        blob = plistlib.dumps({'top': STORED, 'nested': {'list': [STORED, 1]}, 'text': 'example'},
                              fmt=plistlib.PlistFormat.FMT_BINARY)
        old, new = struct.pack('>d', SECONDS), struct.pack('>d', -63114076800.0)
        self.assertIn(old, blob)
        self.assertEqual(self._run(blob.replace(old, new)), {
            'top': OUT_OF_RANGE,
            'nested': str({'list': [OUT_OF_RANGE, 1]}),
            'text': 'example',
        })

    def test_other_values_are_unchanged(self):
        values = {'date': STORED, 'data': b'\x01', 'flag': True}
        expected = {'date': '2024-01-02T03:04:05', 'data': "b'\\x01'", 'flag': 'True'}
        for fmt in (plistlib.PlistFormat.FMT_BINARY, plistlib.PlistFormat.FMT_XML):
            with self.subTest(fmt=fmt):
                self.assertEqual(self._run(plistlib.dumps(values, fmt=fmt)), expected)


if __name__ == '__main__':
    unittest.main()
