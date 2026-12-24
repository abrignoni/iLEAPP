"""Stored value types in ucrt_oob_request.txt, using an invented request file."""
import base64
import os
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import deviceActivator as module

INFO = b"""<?xml version="1.0" encoding="UTF-8"?>
<plist version="1.0"><dict>
<key>BasebandRequestInfo</key>
<dict>
<key>ExampleTrue</key><true/>
<key>ExampleFalse</key><false/>
<key>ExampleEmpty</key><string></string>
<key>ExampleData</key><data>
AQIDBA==
</data>
</dict>
<key>DeviceInfo</key>
<dict><key>ModelNumber</key><string>EXAMPLE1</string></dict>
</dict></plist>"""


class DeviceActivatorTests(unittest.TestCase):

    def test_stored_booleans_and_empty_text_are_not_shown_as_none(self):
        with tempfile.TemporaryDirectory() as folder:
            source = os.path.join(folder, 'ucrt_oob_request.txt')
            with open(source, 'w', encoding='utf-8') as handle:
                handle.write('BODY:\n<dict>\n<key>ActivationInfoXML</key>\n<data>\n'
                             + base64.b64encode(INFO).decode('ascii')
                             + '\n</data>\n<key>RKCertification</key>\n<data>\nAA==\n</data>\n</dict>\n')
            context = SimpleNamespace(get_files_found=lambda: [source], get_report_folder=lambda: folder)
            with patch.object(module, 'device_info') as info:
                _, rows, _ = module.deviceActivator.__wrapped__(context)
        self.assertEqual(rows, [
            ('ExampleTrue', 'True'),
            ('ExampleFalse', 'False'),
            ('ExampleEmpty', ''),
            ('ExampleData', 'AQIDBA=='),
            ('ModelNumber', 'EXAMPLE1'),
        ])
        info.assert_called_once_with('Device Information', 'Model Number', 'EXAMPLE1', source)


if __name__ == '__main__':
    unittest.main()
