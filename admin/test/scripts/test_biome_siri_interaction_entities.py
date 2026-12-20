"""Siri Remembers Interaction History: text fields that also parse as protobuf.

SYNTHETIC input only. The Domain test writes a SEGB v2 file here and runs the artifact on it.
Its control decodes the same file without a typedef, the way the module did before #3216,
and the Domain cell goes blank.
"""
# pylint: disable=protected-access
import struct
import tempfile
import unittest
import zlib
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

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


def _field(number, value):
    """One length-delimited protobuf field (number and length under 128)."""
    return bytes([number * 8 + 2, len(value)]) + value


def _segb_v2(records):
    """A SEGB v2 file of written records, laid out independently of the reader."""
    body, trailer = bytearray(), []
    for data in records:
        body += struct.pack('<Ii', zlib.crc32(data), 0) + data
        trailer.append((len(body), 1))
        body += bytes(-len(body) % 4)
    header = struct.pack('<4sid16s', b'SEGB', len(records), 1000, bytes(16))
    return header + body + b''.join(struct.pack('<iid', end, state, 1000) for end, state in trailer)


class DomainCellTest(unittest.TestCase):
    # b'51234' is also a valid protobuf (field 6, fixed32): unpinned, it decodes to a dict.
    RECORD = _field(1, _field(2, b'PlantedIntent') + _field(3, b'51234') +
                    _field(4, b'com.example.planted'))

    def run_artifact(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'local' / 'record'
            path.parent.mkdir()
            path.write_bytes(_segb_v2([self.RECORD]))
            ctx = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda p: str(Path(p).relative_to(folder)))
            return mod.get_biomeSiriRemembersInteractionHistory.__wrapped__(ctx)

    def test_domain_that_parses_as_protobuf_is_reported(self):
        headers, rows, _ = self.run_artifact()
        self.assertEqual(headers[5], 'Domain')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][2:6], ('Written', 'com.example.planted', 'PlantedIntent', '51234'))
        self.assertEqual(rows[0][0], datetime(2001, 1, 1, 0, 16, 40, tzinfo=timezone.utc))

    def test_control_an_untyped_decode_blanks_the_domain(self):
        with mock.patch.object(mod, 'TYPES', None):
            _, rows, _ = self.run_artifact()
        self.assertEqual(rows[0][3:6], ('com.example.planted', 'PlantedIntent', ''))


if __name__ == '__main__':
    unittest.main()
