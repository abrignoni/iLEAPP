"""depop: parser helpers and end-to-end row shapes, SYNTHETIC input only.

Every value comes from ``synthetic_depop.py``; no device data is involved. The
end-to-end cases run the artifact functions against the generator's container so
the committed fixture and this test stay in step.
"""
# pylint: disable=protected-access  # the test calls the module's helpers directly
import importlib.util
import os
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import depop as module

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('synthetic_depop', HERE / 'synthetic_depop.py')
SYNTH = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNTH)


def _run(function, files):
    paths = []
    with tempfile.TemporaryDirectory() as folder:
        for name, data in files.items():
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            paths.append(str(path))
        context = SimpleNamespace(
            get_files_found=lambda: list(paths),
            get_relative_path=lambda value: os.path.relpath(value, folder).replace('\\', '/'))
        return function.__wrapped__(context)


def _column(headers, rows, name):
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [row[names.index(name)] for row in rows]


class DepopTimestampTest(unittest.TestCase):
    def test_iso_timestamp_requires_a_zone(self):
        self.assertEqual(module._iso_timestamp(None), '')
        self.assertEqual(module._iso_timestamp(''), '')
        self.assertEqual(module._iso_timestamp('2025-12-11T18:59:05'), '')
        self.assertEqual(module._iso_timestamp('not a time'), '')
        self.assertEqual(module._iso_timestamp('2025-12-11T18:59:05Z'),
                         datetime(2025, 12, 11, 18, 59, 5, tzinfo=timezone.utc))
        self.assertEqual(module._iso_timestamp('2025-12-11T18:59:05+01:00'),
                         datetime(2025, 12, 11, 17, 59, 5, tzinfo=timezone.utc))

    def test_unix_seconds_reads_the_epoch_documented_in_the_notes(self):
        self.assertEqual(module._unix_seconds_timestamp(1765477016.5703049),
                         datetime(2025, 12, 11, 18, 16, 56, 570305, tzinfo=timezone.utc))
        self.assertEqual(module._unix_seconds_timestamp('not a time'), '')
        self.assertEqual(module._unix_seconds_timestamp(None), '')


class DepopSyntheticFixtureTest(unittest.TestCase):
    def test_current_container_row_counts(self):
        files = SYNTH.build_files('current')
        headers, rows, _ = _run(module.depop_events, files)
        self.assertEqual(len(rows), 2)
        self.assertEqual(_column(headers, rows, 'Event Time (UTC)')[0],
                         datetime(2025, 12, 11, 18, 59, 5, 770000, tzinfo=timezone.utc))
        headers, rows, _ = _run(module.depop_product_impressions, files)
        self.assertEqual(len(rows), 6)
        self.assertEqual(set(_column(headers, rows, 'Product Identifier')),
                         {f'6500367{index:02d}' for index in range(6)})
        headers, rows, _ = _run(module.depop_sessions, files)
        self.assertEqual(len(rows), 1)
        self.assertEqual(_column(headers, rows, 'App Version'), ['2.375'])

    def test_drift_container_leaves_absent_and_zoneless_values_empty(self):
        files = SYNTH.build_files('drift')
        headers, rows, _ = _run(module.depop_events, files)
        self.assertEqual(len(rows), 2)
        self.assertEqual(_column(headers, rows, 'Event Time (UTC)')[0], '')
        self.assertEqual(_column(headers, rows, 'Attribution Event')[0], None)
        self.assertEqual(_column(headers, rows, 'Session Identifier')[0], None)
        headers, rows, _ = _run(module.depop_sessions, files)
        self.assertEqual(len(rows), 1)
        self.assertEqual(_column(headers, rows, 'Location'), [None])


if __name__ == '__main__':
    unittest.main()
