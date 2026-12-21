"""Biome WiFi reports whether a written record passed its CRC, and leaves it blank on deleted ones."""
import datetime
import inspect
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import biomeDevWifi as module
from scripts.ccl_segb.ccl_segb_common import EntryState


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]

DATA = b'\x0a\x03net\x10\x01'


def record(state, data, crc_passed):
    return types.SimpleNamespace(state=state, data=data, crc_passed=crc_passed, data_start_offset=56,
                                 timestamp1=datetime.datetime(2023, 1, 2))


class BiomeDevWifiCrc(unittest.TestCase):
    def test_crc_passed(self):
        records = [record(EntryState.Written, DATA, True), record(EntryState.Written, DATA, False),
                   record(EntryState.Written, b'\xff', False), record(EntryState.Written, b'', True),
                   record(EntryState.Deleted, b'\x00', False)]
        with tempfile.TemporaryDirectory() as root:
            (Path(root) / 'segment').write_bytes(b'x')
            with mock.patch.object(module, 'read_segb_file', return_value=records):
                rows = named(inspect.unwrap(module.get_biomeDevWifi)(Context(root)))
        self.assertEqual([(row['SEGB State'], row['SSID'], row['CRC Passed']) for row in rows],
                         [('Written', 'net', 'True'), ('Written', 'net', 'False'), ('Deleted', None, None)])


if __name__ == '__main__':
    unittest.main()
