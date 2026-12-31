"""LSC client reports over a made clients.plist."""
import inspect
import plistlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.locServicesconfig import locServicesClientPermissions, locServicesClientTimes

CLIENTS = {
    'MigrationVersionNumber': 3,
    'icom.example.maps:': {'BundleId': 'com.example.maps', 'BundlePath': '/private/var/Maps.app', 'Authorization': 2,
                           'SupportedAuthorizationMask': 3, 'InUseLevel': 1, 'LocationTimeStopped': 600000000.5,
                           'ConsumptionPeriodBegin': 990000000.0},
    'com.example.run': {'Authorization': 4, 'SignificantTimeStarted': 600000100.0},
    'com.example.shop': {'BundleId': 'com.example.shop', 'Authorization': 1},
    'com.example.new': {'BundleId': 'com.example.new', 'Authorization': 9},
    'p/System/A.bundle:p/System/B.bundle': {'BundlePath': '/System/B.bundle', 'VisitTimeStarted': 600000200.0,
                                            'RemoteUsage': {'LocationTimeStopped': 600000300.0, 'Other': 1}},
    'com.example.none': {'BundleId': 'com.example.none'},
}


class TestLocationServiceClients(unittest.TestCase):
    def run_artifact(self, artifact):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'clients.plist'
            path.write_bytes(plistlib.dumps(CLIENTS, sort_keys=False))
            context = SimpleNamespace(get_files_found=lambda: [str(path)], get_relative_path=lambda name: name)
            headers, rows, _ = inspect.unwrap(artifact)(context)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return rows

    def test_every_start_and_stop_time_is_a_row_with_its_client(self):
        self.assertEqual(self.run_artifact(locServicesClientTimes), [
            (datetime(2020, 1, 6, 10, 40, tzinfo=timezone.utc), 'LocationTimeStopped', 'com.example.maps',
             'While Using (2)', 'icom.example.maps:'),
            (datetime(2020, 1, 6, 10, 41, 40, tzinfo=timezone.utc), 'SignificantTimeStarted', 'com.example.run',
             'Always (4)', 'com.example.run'),
            (datetime(2020, 1, 6, 10, 43, 20, tzinfo=timezone.utc), 'VisitTimeStarted', '/System/B.bundle', '',
             'p/System/A.bundle:p/System/B.bundle'),
            (datetime(2020, 1, 6, 10, 45, tzinfo=timezone.utc), 'RemoteUsage LocationTimeStopped', '/System/B.bundle',
             '', 'p/System/A.bundle:p/System/B.bundle')])

    def test_only_entries_with_a_permission_are_listed(self):
        self.assertEqual(self.run_artifact(locServicesClientPermissions), [
            ('com.example.maps', 'While Using (2)', 3), ('com.example.run', 'Always (4)', ''),
            ('com.example.shop', 'Denied (1)', ''), ('com.example.new', 9, '')])


if __name__ == '__main__':
    unittest.main()
