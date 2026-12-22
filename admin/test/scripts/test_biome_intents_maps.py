"""Biome Intents: every entry of an Apple Maps payload reaches the Data column.

SYNTHETIC input only: the payloads are built here, byte by byte.
"""
# pylint: disable=protected-access
import struct
import unittest
from unittest import mock

from scripts import blackboxprotobuf
from scripts.artifacts import biomeIntents as mod


def _field(number, value):
    """One length-delimited protobuf field (tag and length may take two bytes)."""
    def varint(n):
        return bytes([n]) if n < 128 else bytes([n & 127 | 128, n >> 7])
    return varint(number * 8 + 2) + varint(len(value)) + value


def _text(name, value):
    return _field(4, _field(1, name) + _field(2, b'\x08\x01' + _field(2, _field(2, value))))


def _number(name, value):
    return _field(4, _field(1, name) + _field(2, b'\x08\x02' + _field(3, b'\x11' + struct.pack('<d', value))))


def _payload(*entries):
    return _field(2, b'Maps') + _field(1, _field(16, b'Planted place')) + b''.join(entries) + _field(3, b'Show')


class MapsData(unittest.TestCase):
    def data(self, payload):
        """Plain and HTML Data cells for a record whose intent holds this payload."""
        record, _ = blackboxprotobuf.decode_message(_field(2, b'com.apple.Maps') + _field(8, b'plist'))
        plist = {'intent': {'backingStore': {'bytes': payload}}}
        with mock.patch.object(mod, 'get_plist_content', return_value=plist):
            row, row_html = mod._parse_record(record, 'segment', 56)
        return row[12], row_html[12]

    def test_numbers_after_the_source_entry(self):
        # the third entry is a number: Data was empty before
        plain, html = self.data(_payload(_text(b'source', b'com.apple.Maps'), _text(b'element', b'REVEAL'),
                                         _number(b'resultIndex', 3), _text(b'City', b'Planted City')))
        self.assertEqual(plain, 'Show: Planted place; source: com.apple.Maps; element: REVEAL; '
                                'resultIndex: 3.0; City: Planted City')
        self.assertEqual(html, plain.replace('; ', '<br>'))

    def test_entries_past_the_third_are_kept(self):
        plain, _ = self.data(_payload(_text(b'source', b'com.apple.Maps'), _text(b'a', b'1'),
                                      _text(b'b', b'2'), _text(b'title', b'Planted Title')))
        self.assertTrue(plain.endswith('; b: 2; title: Planted Title'))

    def test_text_that_parses_as_protobuf_stays_text(self):
        # b'51234' is also a valid protobuf (field 6, fixed32)
        plain, _ = self.data(_payload(_text(b'ZIP', b'51234'), _text(b'poi_identifier', b''),
                                      _text(b'City', 'Mayag\u00fcez, PR'.encode())))
        self.assertEqual(plain, 'Show: Planted place; ZIP: 51234; poi_identifier: ; City: Mayag\u00fcez, PR')

    def test_one_unread_value_keeps_the_others_and_markup_is_escaped(self):
        plain, html = self.data(_payload(_field(4, _field(1, b'odd') + _field(2, b'\x08\x07')),
                                         _text(b'Name', b'<b>Planted</b>')))
        self.assertEqual(plain, 'Show: Planted place; odd: (value not read); Name: <b>Planted</b>')
        self.assertIn('&lt;b&gt;Planted&lt;/b&gt;', html)


if __name__ == '__main__':
    unittest.main()
