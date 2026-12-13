import plistlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.jamiPreferences import jamiLocationSharingPreferences, jamiRegisteredNames


class TestJamiPreferences(unittest.TestCase):
    def test_single_file_and_nested_copy(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            name = 'com.savoirfairelinux.ring.plist'
            single = root / name
            nested = root / 'mobile/Containers/Data/Application/A/Documents/copy/Library/Preferences' / name
            nested.parent.mkdir(parents=True)
            prefs = {'REGISTERED_NAMES_KEY': {'account': 'registered'},
                     'LIMIT_LOCATION_SHARING_DURATION_KEY': False, 'LOCATION_SHARING_DURATION_KEY': 0}
            for path in (single, nested):
                path.write_bytes(plistlib.dumps(prefs))
            context = Mock()
            context.get_files_found.return_value = [single, nested]
            context.get_relative_path.side_effect = lambda path: str(Path(path).relative_to(root))
            for parser, expected in ((jamiRegisteredNames, ('account', 'registered', name)),
                                     (jamiLocationSharingPreferences, ('No', 0, name))):
                with self.subTest(parser=parser.__name__):
                    _, rows, source = parser.__wrapped__(context)
                    self.assertEqual(rows, [expected])
                    self.assertEqual(source, str(single))
