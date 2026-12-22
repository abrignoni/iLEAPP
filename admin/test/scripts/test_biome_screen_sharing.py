"""Biome - Screen Sharing on synthetic SEGB files."""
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

from scripts.artifacts import biomeScreenSharing as sharing  # pylint: disable=wrong-import-position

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


class BiomeScreenSharingTest(unittest.TestCase):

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

    def test_both_stream_names_and_deleted_records(self):
        rows, _, log = self.run_on(sharing, 'biomeScreenSharing', {
            'Biome/streams/restricted/Screen.Sharing/local/1': segb(
                (WRITTEN, message({1: 1, 2: 2})), (DELETED, bytes(4)), (WRITTEN, message({1: 0, 2: 7}))),
            'Biome/streams/public/ScreenSharing/local/2': segb((WRITTEN, message({1: 1})))})
        self.assertEqual(sorted((row['Filename'], row['Is Start'], row['Type']) for row in rows),
                         [('1', 'False (0)', 'Unknown value (7)'), ('1', 'True (1)', 'AirPlayMirroring (2)'),
                          ('2', 'True (1)', '')])
        self.assertEqual({row['SEGB Timestamp'] for row in rows}, {TIME})
        self.assertEqual(log, ['Screen Sharing: 1 record(s) in a state other than Written are not listed'])

    def test_unreadable_file_and_tombstone_do_not_stop_the_rest(self):
        base = 'Biome/streams/restricted/Screen.Sharing/local/'
        twice = message({2: 1}) + message({2: 2})
        good = segb((WRITTEN, b'\xff'), (WRITTEN, twice), (WRITTEN, message({1: 1, 2: 1})))
        rows, _, log = self.run_on(sharing, 'biomeScreenSharing', {
            base + '0': b'not a SEGB file' * 9, base + '1': good, base + 'tombstone/2': good})
        self.assertEqual([(row['Filename'], row['Type']) for row in rows], [('1', 'Unspecified (1)')])
        self.assertEqual(len(log), 3)
        self.assertIn('could not finish reading 0', log[0])
        self.assertIn('could not decode record', log[1])
        self.assertIn('could not decode record', log[2])

    def test_a_record_that_fails_its_checksum_is_listed_and_marked(self):
        data = segb((WRITTEN, message({1: 1, 2: 1})), (WRITTEN, message({1: 0, 2: 1})))
        data = data.replace(message({1: 0, 2: 1}), message({1: 0, 2: 2}))
        rows, _, _ = self.run_on(sharing, 'biomeScreenSharing', {
            'Biome/streams/restricted/Screen.Sharing/local/1': data})
        self.assertEqual([(row['Type'], row['CRC Passed']) for row in rows],
                         [('Unspecified (1)', 'True'), ('AirPlayMirroring (2)', 'False')])


if __name__ == '__main__':
    unittest.main()
