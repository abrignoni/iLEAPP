"""Biome artifacts that show whether a written record passed its checksum, blank on deleted ones.

SYNTHETIC input only: the records are made here and no file is read.
"""
import datetime
import importlib
import inspect
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from scripts.ccl_segb.ccl_segb_common import EntryState

# module, artifact, whether deleted records give a row
ARTIFACTS = (
    ('biomeStreams', 'biomeProactiveMail', True),
    ('biomeStreams', 'biomeProactiveMessages', True),
    ('biomeStreams', 'biomeMessagesRead', True),
    ('biomeStreams', 'biomeScreenTimeAppUsage', True),
    ('biomeDeviceStateStreams', 'get_biomeScreenLocked', True),
    ('biomeHardware', 'get_biomeHardware', True),
    ('biomeDiscoverabilitySignals', 'get_biomeDiscoverabilitySignals', True),
    ('biomeFrontBoardDisplayElement', 'get_biomeFrontBoardDisplayElement', True),
    ('biomeLocationSemantic', 'biomeLocationSemantic', False),
)
# share a record reader with the ones above and keep their columns
UNCHANGED = (
    ('biomeStreams', 'biomeKeyboardTokens'),
    ('biomeDeviceStateStreams', 'get_biomeKeybagLocked'),
)
STREAM = Path('streams/restricted/Location.Semantic/local/segment')


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(self.root / STREAM)]

    def get_relative_path(self, path):
        return '/' + Path(path).relative_to(self.root).as_posix()

    def create_artifact_result(self, headers):
        return Result(headers)


class Result:
    def __init__(self, headers):
        self.headers, self.rows = headers, []

    def add_row(self, row):
        self.rows.append(row)

    def set_source_path(self, _path):
        pass


def record(state, data, crc_passed):
    return types.SimpleNamespace(state=state, data=data, crc_passed=crc_passed, data_start_offset=56,
                                 timestamp1=datetime.datetime(2026, 1, 2))


# one field 1: a number for the two device state streams, a short string for the rest
TEXT, NUMBER = b'\x0a\x01a', b'\x08\x01'


def run(module_name, artifact):
    data = NUMBER if module_name == 'biomeDeviceStateStreams' else TEXT
    records = [record(EntryState.Written, data, True), record(EntryState.Written, data, False),
               record(EntryState.Deleted, b'\x00\x00', False)]
    module = importlib.import_module(f'scripts.artifacts.{module_name}')
    with tempfile.TemporaryDirectory() as root:
        (Path(root) / STREAM).parent.mkdir(parents=True)
        (Path(root) / STREAM).write_bytes(b'x')
        with mock.patch.object(module, 'read_segb_file', return_value=records):
            result = inspect.unwrap(getattr(module, artifact))(Context(root))
    headers, rows = (result.headers, result.rows) if isinstance(result, Result) else result[:2]
    return [h[0] if isinstance(h, tuple) else h for h in headers], rows


class CrcPassedColumn(unittest.TestCase):
    def test_written_and_deleted(self):
        for module_name, artifact, deleted in ARTIFACTS:
            with self.subTest(artifact=artifact):
                names, rows = run(module_name, artifact)
                self.assertEqual({len(row) for row in rows}, {len(names)})
                self.assertEqual([row[names.index('CRC Passed')] for row in rows],
                                 ['True', 'False'] + [None] * deleted)
                self.assertEqual({(row[names.index('Filename')], row[names.index('Offset')])
                                  for row in rows}, {('segment', 56)})

    def test_artifacts_that_share_the_reader(self):
        for module_name, artifact in UNCHANGED:
            with self.subTest(artifact=artifact):
                names, rows = run(module_name, artifact)
                self.assertNotIn('CRC Passed', names)
                self.assertEqual({len(row) for row in rows}, {len(names)})
                self.assertEqual({row[names.index('Offset')] for row in rows}, {56})


if __name__ == '__main__':
    unittest.main()
