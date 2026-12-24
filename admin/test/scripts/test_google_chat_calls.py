"""Google Chat reports the status, end time and link of a Google Meet call entry. Constructed values."""
import pathlib
import sys
import unittest
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import googleChat  # pylint: disable=wrong-import-position

LINK = 'https://meet.google.com/aaa-bbbb-ccc'
ENDED = 1_700_000_090
ENDED_UTC = datetime(2023, 11, 14, 22, 14, 50, tzinfo=timezone.utc)


def _varint(value):
    out = bytearray()
    while value > 0x7f:
        out.append(value & 0x7f | 0x80)
        value >>= 7
    return bytes(out + bytes([value]))


def _field(number, value):
    """A protobuf field: an int as a varint, bytes with their length."""
    if isinstance(value, int):
        return _varint(number << 3) + _varint(value)
    return _varint(number << 3 | 2) + _varint(len(value)) + value


def _entry(call_data, client=1):
    """One annotation of type 17 (GSUITE_INTEGRATION)."""
    integration = _field(1, client) + (_field(6, call_data) if call_data else b'')
    return _field(1, _field(1, 17) + _field(16, integration))


def _call_data(status, ended=None):
    meet = _field(2, LINK.encode()) + _field(3, 2)
    return (_field(1, _field(1, meet)) + _field(2, status)
            + (_field(3, _field(1, ended) + _field(2, 5)) if ended else b''))


def ended_call():
    """The annotation column of a message whose call ended at ENDED."""
    return _entry(_call_data(3, ENDED))


def _call(blob):
    return googleChat._call(blob)  # pylint: disable=protected-access


class GoogleChatCallTests(unittest.TestCase):

    def test_an_ended_call_with_its_end_time(self):
        self.assertEqual(_call(ended_call()), (ENDED_UTC, 'CALL_ENDED', LINK))

    def test_a_call_with_no_end_time(self):
        self.assertEqual(_call(_entry(_call_data(2))), ('', 'CALL_MISSED', LINK))

    def test_a_status_the_proto_does_not_name_is_kept(self):
        self.assertEqual(_call(_entry(_call_data(9)))[1], 9)

    def test_a_call_among_other_entries(self):
        other = _field(1, _field(1, 13) + _field(10, _field(3, b'photo.jpg')))
        self.assertEqual(_call(other + _entry(_call_data(1))), ('', 'CALL_STARTED', LINK))

    def test_entries_that_are_not_calls_give_nothing(self):
        for blob in (None, b'', b'\xfe\xff\x00', _entry(b'', client=2),
                     _field(1, _field(1, 13) + _field(10, _field(3, b'photo.jpg')))):
            self.assertEqual(_call(blob), ('', '', ''))

    def test_the_columns(self):
        class _Context:
            """ A context with no files. """
            @staticmethod
            def get_files_found():
                return []

        headers, _rows, _source = getattr(googleChat.google_chat, '__wrapped__')(_Context)
        for name in (('Call End Time', 'datetime'), 'Call Status', 'Meeting Link'):
            self.assertIn(name, headers)


if __name__ == '__main__':
    unittest.main()
