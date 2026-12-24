"""appleLocationd converts the locationd time keys whose unit has a source and leaves the others as stored.

The plist is synthetic, written here, so no value comes from an extraction.
"""
import os
import plistlib
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import appleLocationd as module


class AppleLocationdTests(unittest.TestCase):

    def _rows(self, content):
        with tempfile.TemporaryDirectory() as root:
            path = os.path.join(root, 'com.apple.locationd.plist')
            with open(path, 'wb') as handle:
                handle.write(plistlib.dumps(content, sort_keys=False))
            with mock.patch.object(module, 'device_info'):
                headers, rows, _ = module.appleLocationd.__wrapped__(
                    SimpleNamespace(get_files_found=lambda: [path]))
        self.assertEqual(headers, ('Property', 'Property Value'))
        return rows

    def test_keys_with_a_sourced_unit_are_shown_in_utc(self):
        keys = ('steadinessClassificationNextClassificationTime', 'VO2MaxCloudKitLastForcedFetch',
                'kP6MWDNextEstimateTime', 'VO2MaxCloudKitManagerNextActivityTime',
                'VO2MaxRetrocomputeNextPreprocessingTime',
                'PlaceInferenceTimestampOfLastBestLocationRequestForFidelityLowWithPreciseLocation')
        # 86400.5 seconds after 2001-01-01 00:00:00 UTC
        rows = self._rows({key: 86400.5 for key in keys})
        self.assertEqual(rows, [(key, datetime(2001, 1, 2, tzinfo=timezone.utc)) for key in keys])

    def test_other_values_and_a_zero_are_shown_as_stored(self):
        stored = {'lastFirmwareVersionForAllTagsSubmission': 700000000.0,
                  'lastTravelingWithAccessoriesMetricsSubmission': 700000000.25,
                  'steadinessClassificationNextClassificationTime': 0.0,
                  'ObsoleteDataDeleted': True}
        self.assertEqual(self._rows(stored), list(stored.items()))


if __name__ == '__main__':
    unittest.main()
