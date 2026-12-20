"""Siri Remembers Interaction History: entity text that also parses as protobuf."""
# pylint: disable=protected-access
import unittest

from scripts import blackboxprotobuf
from scripts.artifacts import biomeSiriRemembersInteractionHistory as mod

_B = {'type': 'bytes', 'name': ''}
_ENCODE_TYPES = {
    '2': {'type': 'message', 'name': '', 'message_typedef': {
        '1': _B,
        '2': {'type': 'message', 'name': '', 'message_typedef': {'1': _B, '4': _B}}}},
}


def _decode(record):
    data = bytes(blackboxprotobuf.encode_message(record, _ENCODE_TYPES))
    decoded, _ = blackboxprotobuf.decode_message(data, mod.TYPES)
    return decoded


class EntityParametersTest(unittest.TestCase):
    def test_identifier_that_parses_as_protobuf_is_kept(self):
        # b'51234' is also a valid protobuf (field 6, fixed32), so an unpinned decode drops it.
        record = {'2': {'1': b'contact', '2': [
            {'1': b'51234', '4': b'{"name": "Planted Name"}'},
            {'1': b'51235'},
        ]}}
        self.assertEqual(mod._parameters(_decode(record)),
                         'contact: 51234 (Planted Name); contact: 51235')

    def test_key_that_parses_as_protobuf_is_kept(self):
        record = {'2': {'1': b'51234', '2': {'1': b'plain'}}}
        self.assertEqual(mod._parameters(_decode(record)), '51234: plain')


if __name__ == '__main__':
    unittest.main()
