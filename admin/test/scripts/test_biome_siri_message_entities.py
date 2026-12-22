"""Siri Remembers Message History: every entity of a parameter is kept.

SYNTHETIC input only. The decoder stores an entity whose unpinned fields differ in type from an
earlier entity's under '2-1'. The control decodes the same bytes without the pins on fields 3,
5 and 6, and that key appears.
"""
# pylint: disable=protected-access
import copy
import unittest

from scripts import blackboxprotobuf
from scripts.artifacts import biomeSiriRemembersCallHistory as call
from scripts.artifacts import biomeSiriRemembersMessageHistory as mod


def _field(number, value):
    """One length-delimited protobuf field (number and length under 128)."""
    return bytes([number * 8 + 2, len(value)]) + value


def _entity(value, extra, number=5):
    return _field(2, _field(1, value) + _field(number, extra))


# Parses as a message in the first entity and only as bytes in the second.
MESSAGE = _field(1, b'\x08\x01')
PLAIN = b'\xff\xff\xff'


def _decode(*parameters, typedef=None):
    data = b''.join(_field(2, parameter) for parameter in parameters)
    decoded, _ = blackboxprotobuf.decode_message(data, typedef or mod.TYPESS)
    return decoded


def _unpinned():
    typedef = copy.deepcopy(mod.TYPESS)
    entity = typedef['2']['message_typedef']['2']['message_typedef']
    del entity['3'], entity['5'], entity['6']
    return typedef


class MessageEntitiesTest(unittest.TestCase):
    def test_entity_in_a_later_parameter_is_kept(self):
        for number in (3, 5, 6):
            with self.subTest(field=number):
                parameters = (_field(1, b'sender') + _entity(b'Planted One', MESSAGE, number),
                              _field(1, b'recipients') + _entity(b'Planted Two', PLAIN, number))
                self.assertEqual(mod._participants(_decode(*parameters)),
                                 {'sender': 'Planted One', 'recipients': 'Planted Two'})
                control = _decode(*parameters, typedef=_unpinned())
                self.assertIn('2-1', control['2'][1])
                self.assertEqual(mod._participants(control), {'sender': 'Planted One'})

    def test_call_history_has_the_same_pins(self):
        self.assertEqual(call.TYPESS['2'], mod.TYPESS['2'])

    def test_entities_of_one_parameter_keep_their_order(self):
        message = _decode(_field(1, b'recipients') + _entity(b'Planted One', MESSAGE) +
                          _entity(b'Planted Two', PLAIN) + _entity(b'Planted Three', MESSAGE))
        self.assertEqual(mod._participants(message),
                         {'recipients': 'Planted One; Planted Two; Planted Three'})


if __name__ == '__main__':
    unittest.main()
