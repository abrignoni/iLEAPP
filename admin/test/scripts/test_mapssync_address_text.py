"""Maps Sync reads address text as UTF-8, and as Latin-1 only when it is not UTF-8. Every value is made up."""
import unittest

from scripts.artifacts import mapsSync as module

LINES = ['Café 1'.encode(), 'Ã© 2'.encode(), b'Caf\xe9 3', b'Main St 4']
TEXT = ' Café 1 Ã© 2 Café 3 Main St 4'


def field(number, value):
    """One length-delimited protobuf field."""
    tag, out = number << 3 | 2, b''
    while tag > 127:
        out, tag = out + bytes([tag & 127 | 128]), tag >> 7
    return out + bytes([tag, len(value)]) + value


class AddressText(unittest.TestCase):

    def test_map_item(self):
        blob = field(1, field(101, field(2, b''.join(field(11, line) for line in LINES))))
        self.assertEqual(module._parse_mapitem_blob(blob), TEXT)  # pylint: disable=protected-access

    def test_journey_destination(self):
        read = module._journey_addresses  # pylint: disable=protected-access
        self.assertEqual(read({'1': [{'1': {'2': LINES[0]}}]}, {}, 'x'), 'x Café 1')
        self.assertEqual(read({'1': [{'1': {'2': {'6': LINES}}}]}, {}, ''), TEXT)
        self.assertEqual(read({'1': [{'1': {}}]}, {'1': {'101': {'2': {'11': LINES}}}}, ''), TEXT)


if __name__ == '__main__':
    unittest.main()
