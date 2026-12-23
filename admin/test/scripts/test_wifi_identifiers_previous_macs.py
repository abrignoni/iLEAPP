"""Network Interface Identifiers: earlier addresses kept for an interface. Synthetic plist."""
import plistlib
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import wifiIdentifiers

INTERFACES = [
    {'BSD Name': 'en0', 'IOMACAddress': bytes.fromhex('020000000001'),
     'SCNetworkInterfaceInfo': {'UserDefinedName': 'Synthetic Wi-Fi'}},
    {'BSD Name': 'en3', 'IOMACAddress': bytes.fromhex('020000000010'),
     'SCNetworkInterfaceInfo': {'UserDefinedName': 'Synthetic adapter'},
     'MatchingMACs': [bytes.fromhex('02000000000f'), bytes.fromhex('0200000000ab')]},
    {'BSD Name': 'pdp_ip0', 'SCNetworkInterfaceInfo': {'UserDefinedName': 'Synthetic cellular'}},
]


class TestPreviousMacAddresses(unittest.TestCase):
    def test_previous_addresses_are_listed_beside_the_current_one(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'NetworkInterfaces.plist'
            path.write_bytes(plistlib.dumps({'Interfaces': INTERFACES}))
            context = SimpleNamespace(get_files_found=lambda: [str(path)])
            with patch.object(wifiIdentifiers, 'device_info') as device_info:
                headers, rows, source = wifiIdentifiers.wifiIdentifiers.__wrapped__(context)
        self.assertEqual(headers, ('MAC Address', 'Previous MAC Addresses', 'Display Name', 'BSD Name'))
        self.assertEqual(rows, [
            ('02:00:00:00:00:01', '', 'Synthetic Wi-Fi', 'en0'),
            ('02:00:00:00:00:10', '02:00:00:00:00:0F, 02:00:00:00:00:AB', 'Synthetic adapter', 'en3'),
            ('N/A', '', 'Synthetic cellular', 'pdp_ip0'),
        ])
        self.assertEqual(source, str(path))
        # Device Information keeps the current addresses only
        self.assertEqual([call.args[2] for call in device_info.call_args_list],
                         ['Synthetic Wi-Fi: 02:00:00:00:00:01', 'Synthetic adapter: 02:00:00:00:00:10'])


if __name__ == '__main__':
    unittest.main()
