"""The Google Drive account decoder must not need field 2 to read the identity fields."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts import blackboxprotobuf  # noqa: E402  pylint: disable=wrong-import-position
from scripts.artifacts.googleDrive import _decode_account_proto  # noqa: E402  pylint: disable=wrong-import-position

TEXT = {'type': 'bytes', 'name': ''}
ACCOUNT = {'1': {'type': 'int', 'name': ''}, '2': TEXT, '3': TEXT, '5': TEXT, '8': TEXT}
DRIVEWAY = {'1': {'type': 'int', 'name': ''},
            '2': {'type': 'message', 'name': '',
                  'message_typedef': {'1': {'type': 'message', 'name': '',
                                            'message_typedef': ACCOUNT},
                                      '5': {'type': 'int', 'name': ''}}}}
LEGACY = {'1': {'type': 'message', 'name': '', 'message_typedef': ACCOUNT}}
IDENTITY = {'1': 1, '3': b'Test User', '5': b'https://example.com/photo', '8': b'user@example.com'}
EXPECTED = {'email': 'user@example.com', 'name': 'Test User',
            'image': 'https://example.com/photo'}
BLANK = {'email': '', 'name': '', 'image': ''}


class GoogleDriveAccount(unittest.TestCase):
    def decode(self, message, typedef):
        return _decode_account_proto(bytes(blackboxprotobuf.encode_message(message, typedef)))

    def test_driveway_account_without_field_2(self):
        self.assertEqual(self.decode({'1': 3, '2': {'1': IDENTITY}}, DRIVEWAY), EXPECTED)

    def test_driveway_account_with_field_2(self):
        account = dict(IDENTITY, **{'2': b'100000000000000000001'})
        self.assertEqual(self.decode({'1': 3, '2': {'1': account}}, DRIVEWAY), EXPECTED)

    def test_account_value(self):
        self.assertEqual(self.decode({'1': IDENTITY}, LEGACY), EXPECTED)

    def test_driveway_account_without_an_account_message(self):
        self.assertEqual(self.decode({'1': 3, '2': {'5': 1}}, DRIVEWAY), BLANK)


if __name__ == '__main__':
    unittest.main()
