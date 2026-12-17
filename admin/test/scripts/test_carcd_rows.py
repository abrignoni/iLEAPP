"""carCD reports the locationd LastVehicleConnection arrays as typed UTC times."""
import os
import plistlib
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if REPO not in sys.path:
    sys.path.insert(0, REPO)

from scripts.artifacts import carCD as module  # noqa: E402


def _run(plist):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'cache.plist')
        with open(path, 'wb') as f:
            plistlib.dump(plist, f)
        ctx = SimpleNamespace(get_files_found=lambda: [path])
        with mock.patch.object(module, 'device_info'):
            return module.carCD.__wrapped__(ctx)


class CarCDRows(unittest.TestCase):
    def test_v2_array(self):
        headers, rows, _ = _run({'LastVehicleConnectionV2': [100.5, 200.0, 'Car', '', '', 300.0]})
        self.assertEqual(headers[:3], (('Last Connected', 'datetime'), ('Last Disconnected', 'datetime'),
                                       ('Other Time Value', 'datetime')))
        self.assertEqual(rows, [(
            datetime(2001, 1, 1, 0, 1, 40, 500000, tzinfo=timezone.utc),
            datetime(2001, 1, 1, 0, 3, 20, tzinfo=timezone.utc),
            datetime(2001, 1, 1, 0, 5, tzinfo=timezone.utc),
            'Car', 'LastVehicleConnectionV2')])

    def test_v1_array(self):
        _, rows, _ = _run({'LastVehicleConnection': [0, 60, 'Car', 120]})
        self.assertEqual(rows[0][0], datetime(2001, 1, 1, tzinfo=timezone.utc))
        # the number after the text is the disconnect here; the middle one is the other value
        self.assertEqual(rows[0][1], datetime(2001, 1, 1, 0, 2, tzinfo=timezone.utc))
        self.assertEqual(rows[0][2], datetime(2001, 1, 1, 0, 1, tzinfo=timezone.utc))

    def test_distant_past_and_future_are_empty(self):
        _, rows, _ = _run({'LastVehicleConnectionV2': [-63114076800, 63113904000, 'Car', '', '', 5.0]})
        self.assertIsNone(rows[0][0])
        self.assertIsNone(rows[0][1])

    def test_value_that_is_not_a_number_is_empty(self):
        _, rows, _ = _run({'LastVehicleConnection': ['x', 60, 'Car']})
        self.assertIsNone(rows[0][0])
        self.assertIsNone(rows[0][1])

    def test_no_key_no_rows(self):
        _, rows, _ = _run({'CalibrationUDID': 'abc'})
        self.assertEqual(rows, [])


if __name__ == '__main__':
    unittest.main()
