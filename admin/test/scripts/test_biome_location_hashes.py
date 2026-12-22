"""Biome - Location Hashed Coordinates on synthetic SEGB files."""
import pathlib
import struct
import sys
import tempfile
import unittest
import zlib
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import biomeLocationHashedCoordinates as hashes  # pylint: disable=wrong-import-position

WRITTEN, DELETED = 1, 3
TIME = datetime(2025, 8, 24, 12, 0, tzinfo=timezone.utc)
SECONDS = (TIME - datetime(2001, 1, 1, tzinfo=timezone.utc)).total_seconds()


def varint(value):
    value &= (1 << 64) - 1
    out = bytearray()
    while value > 0x7f:
        out.append(value & 0x7f | 0x80)
        value >>= 7
    return bytes(out) + bytes([value])


def message(fields):
    return b''.join(varint(number << 3) + varint(value) for number, value in fields.items())


def segb(*entries):
    """A SEGB version 2 file holding (state, payload) entries, all at TIME."""
    data, trailer = bytearray(), bytearray()
    for state, payload in entries:
        data += struct.pack('<Ii', zlib.crc32(payload), 0) + payload
        trailer += struct.pack('<iid', len(data), state, SECONDS)
        data += bytes(-len(data) % 4)
    return struct.pack('<4sid16s', b'SEGB', len(entries), SECONDS, bytes(16)) + data + trailer


class BiomeLocationHashesTest(unittest.TestCase):

    def run_on(self, module, artifact, files):
        """(rows as dicts, source, logged lines) for {path below the evidence root: bytes}."""
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for name, data in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(data)
            context = SimpleNamespace(
                get_files_found=lambda: [str(root / name) for name in files],
                get_relative_path=lambda path: pathlib.Path(path).relative_to(root).as_posix())
            with mock.patch.object(module, 'logfunc') as log:
                headers, rows, source = getattr(module, artifact).__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return ([dict(zip(names, row)) for row in rows], source.replace(folder, ''),
                [call.args[0] for call in log.call_args_list])

    def hashed(self, files):
        base = 'Library/Biome/streams/restricted/Location.HashedCoordinates/local/'
        return self.run_on(hashes, 'biomeLocationHashedCoordinates',
                           {base + name: data for name, data in files.items()})

    def test_hashes_are_exact_text_and_ranges_are_named(self):
        rows, source, _ = self.hashed({'1': segb((WRITTEN, message({
            1: -9223372036854775807, 2: 9007199254740993, 3: 5, 8: 2, 9: 10, 10: 1, 11: 0,
            12: 3, 13: 0, 14: 9})))})
        row = rows[0]
        self.assertEqual(row['SEGB Timestamp'], TIME)
        self.assertEqual([row['Location Hash (300 m)'], row['Location Hash (2500 m)'],
                          row['Location Hash (156 km)']],
                         ['-9223372036854775807', '9007199254740993', '5'])
        self.assertEqual([row['Speed Range'], row['Altitude Range'], row['Distance From Home Range']],
                         ['TwentyFourPlus (10)', 'ZeroToHundred (1)', 'Unknown (0)'])
        self.assertEqual(row['Distance From Work, Gym or School Range'],
                         'Work: TwoHundredToFiveHundred (3), School: FiveThousandPlus (9)')
        self.assertEqual((row['Floor'], row['Filename']), (2, '1'))
        self.assertTrue(source.endswith('Location.HashedCoordinates/local'))

    def test_absent_fields_are_blank_and_an_unlisted_number_is_kept(self):
        rows, _, _ = self.hashed({'1': segb((WRITTEN, message({1: 7, 9: 99})))})
        self.assertEqual(rows[0]['Speed Range'], 'Unknown value (99)')
        for column in ('Location Hash (2500 m)', 'Altitude Range', 'Distance From Home Range',
                       'Distance From Work, Gym or School Range', 'Floor'):
            self.assertEqual(rows[0][column], '', column)

    def test_deleted_tombstone_and_unreadable_files_do_not_stop_the_rest(self):
        good = segb((DELETED, bytes(12)), (WRITTEN, b'\xff'), (WRITTEN, message({1: 7})))
        rows, _, log = self.hashed({'0': b'not a SEGB file' * 9, '1': good, 'tombstone/2': good})
        self.assertEqual([(row['Location Hash (300 m)'], row['Filename']) for row in rows], [('7', '1')])
        self.assertEqual(len(log), 3)
        self.assertIn('could not finish reading 0', log[0])
        self.assertIn('could not decode record', log[1])
        self.assertIn('1 record(s) in a state other than Written', log[2])

    def test_a_repeated_field_costs_only_its_own_record(self):
        good = message({1: 7, 9: 1})
        for field in (1, 9):
            rows, _, log = self.hashed({'1': segb((WRITTEN, good), (WRITTEN, good + message({field: 2})), (WRITTEN, good))})
            self.assertEqual([row['Location Hash (300 m)'] for row in rows], ['7', '7'], field)
            self.assertIn('stored more than once', log[0])

    def test_a_record_that_fails_its_checksum_is_listed_and_marked(self):
        data = segb((WRITTEN, message({1: 7})), (WRITTEN, message({1: 8})))
        rows, _, _ = self.hashed({'1': data.replace(message({1: 8}), message({1: 9}))})
        self.assertEqual([(row['Location Hash (300 m)'], row['CRC Passed']) for row in rows],
                         [('7', 'True'), ('9', 'False')])


if __name__ == '__main__':
    unittest.main()
