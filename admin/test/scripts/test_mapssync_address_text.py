"""Maps Sync reads address text as UTF-8, and as Latin-1 only when it is not UTF-8. Every value is made up."""
import unittest

from scripts import blackboxprotobuf
from scripts.artifacts import mapsSync as module

LINES = ['Café 1'.encode(), 'Ã© 2'.encode(), b'Caf\xe9 3', b'Main St 4']
TEXT = ' Café 1 Ã© 2 Café 3 Main St 4'


def _varint(value):
    out = bytearray()
    while value > 127:
        out.append(value & 127 | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


def field(number, value):
    """One length-delimited protobuf field."""
    return _varint(number << 3 | 2) + _varint(len(value)) + value


def _journey_blob(address_lines):
    """Synthetic ZROUTEREQUESTSTORAGE blob with a 'create' action and typed destination lines."""
    action = field(3, b'init') + field(1, field(3, b'create'))
    event = field(4, field(8, field(1, b'other'))) + field(4, field(8, field(31, action)))
    first_wp = field(1, field(2, field(1, event)))
    dest = (
        field(3, b'\x09' + b'\x00' * 8 + b'\x11' + b'\x00' * 8)
        + field(4, field(1, b'United States'))
        + field(5, b'Akron')
        + b''.join(field(6, line) for line in address_lines)
    )
    last_wp = field(1, field(1, field(2, dest)))
    return first_wp + last_wp


class AddressText(unittest.TestCase):

    def test_map_item(self):
        blob = field(1, field(101, field(2, b''.join(field(11, line) for line in LINES))))
        self.assertEqual(module._parse_mapitem_blob(blob), TEXT)  # pylint: disable=protected-access

    def test_journey_destination(self):
        read = module._journey_addresses  # pylint: disable=protected-access
        self.assertEqual(read({'1': [{'1': {'2': LINES[0]}}]}, {}, 'x'), 'x Café 1')
        self.assertEqual(read({'1': [{'1': {'2': {'6': LINES}}}]}, {}, ''), TEXT)
        self.assertEqual(read({'1': [{'1': {}}]}, {'1': {'101': {'2': {'11': LINES}}}}, ''), TEXT)

    def test_journey_blob_decodes_field_2_when_address_line_resembles_protobuf(self):
        blob = _journey_blob((b'Akron, OH', b'United States'))
        unguessed, _ = blackboxprotobuf.decode_message(blob)
        self.assertIsInstance(unguessed['1'][-1]['1']['2'], bytes)
        self.assertEqual(
            module._parse_journey_blob(blob),  # pylint: disable=protected-access
            ' Akron, OH United States',
        )

    def test_journey_blob_handles_single_address_line(self):
        blob = _journey_blob((b'42 Example Rd',))
        self.assertEqual(
            module._parse_journey_blob(blob),  # pylint: disable=protected-access
            ' 42 Example Rd',
        )

    def test_journey_blob_falls_back_to_untyped_decode_when_field_2_is_plain_bytes(self):
        action = field(3, b'init') + field(1, field(3, b'create'))
        event = field(4, field(8, field(1, b'other'))) + field(4, field(8, field(31, action)))
        blob = field(1, field(2, field(1, event))) + field(1, field(1, field(2, b'742 Evergreen Terrace')))
        self.assertEqual(
            module._parse_journey_blob(blob),  # pylint: disable=protected-access
            ' 742 Evergreen Terrace',
        )

    def test_mapitem_blob_decodes_field_101_nested_under_journey_field_path(self):
        lines = field(11, b'100 Nested Ave') + field(11, b'Suite 2')
        blob = field(1, field(1, field(2, field(3, field(101, field(2, lines))))))
        self.assertEqual(
            module._parse_mapitem_blob(blob),  # pylint: disable=protected-access
            ' 100 Nested Ave Suite 2',
        )

    def test_journey_blob_keeps_recovered_destination_before_malformed_event(self):
        bad_event = field(4, field(8, field(31, field(3, b'only-one'))))
        event = (
            field(4, field(8, field(1, b'other')))
            + field(4, field(8, field(31, field(3, b'init') + field(1, field(3, b'create')))))
            + bad_event
        )
        dest = (
            field(3, b'\x09' + b'\x00' * 8 + b'\x11' + b'\x00' * 8)
            + field(4, field(1, b'United States'))
            + field(5, b'Akron')
            + field(6, b'Akron, OH')
            + field(6, b'United States')
        )
        blob = field(1, field(2, field(1, event))) + field(1, field(1, field(2, dest)))
        self.assertEqual(
            module._parse_journey_blob(blob),  # pylint: disable=protected-access
            ' Akron, OH United States',
        )

    def test_journey_blob_keeps_plain_bytes_destination_before_malformed_event(self):
        bad_event = field(4, field(8, field(31, field(3, b'only-one'))))
        event = (
            field(4, field(8, field(1, b'other')))
            + field(4, field(8, field(31, field(3, b'init') + field(1, field(3, b'create')))))
            + bad_event
        )
        blob = field(1, field(2, field(1, event))) + field(1, field(1, field(2, b'742 Evergreen Terrace')))
        self.assertEqual(
            module._parse_journey_blob(blob),  # pylint: disable=protected-access
            ' 742 Evergreen Terrace',
        )


if __name__ == '__main__':
    unittest.main()
