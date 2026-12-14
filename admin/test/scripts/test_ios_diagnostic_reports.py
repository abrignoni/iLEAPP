"""Date ranges in the diagnostic version fallback. The report index still reads .ips only."""
import fnmatch
import json
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import iosDiagnosticReports as reports
from scripts.artifacts import iosVersionDiagnosticReports as module
from scripts.ilapfuncs import iOS


class IosOsVersionsTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        crash = os.path.join(self.root, 'private', 'var', 'mobile', 'Library', 'Logs', 'CrashReporter')
        analytics = os.path.join(self.root, 'private', 'var', 'db', 'analyticsd')
        self.installed = []
        self.files = [
            self.write(crash, 'JetsamEvent-2024-01-02-030405.ips',
                       {'os_version': 'iPhone OS 17.1 (21B80)', 'timestamp': '2024-01-02 03:04:05.00 +0100'}),
            self.write(crash, 'Analytics-Journal-2024-03-01-000000.ips.ca.synced',
                       {'os_version': 'iPhone OS 17.1 (21B80)', 'timestamp': '2024-03-01 00:00:00.00 +0000'}),
            self.write(analytics, 'Analytics-2023-12-01-000000.ips',
                       {'os_version': 'iPhone OS 16.5 (20F66)', 'timestamp': '2023-12-01 12:00:00.00 -0500'}),
            self.write(crash, 'stacks-2024-02-01-000000.ips', {'bug_type': '288'}),
            self.write(crash, 'rtcreportingd_messageLog.ips', None),
            self.write(crash, '._JetsamEvent-2024-01-02-030405.ips', {'os_version': 'iPhone OS 1.0'}),
        ]

    @staticmethod
    def write(folder, name, meta):
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, name)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write((json.dumps(meta) if meta is not None else 'plain text') + '\n{}\n')
        return path

    def context(self):
        return SimpleNamespace(get_files_found=lambda: self.files, get_relative_path=self.rel,
                               set_installed_os_version=self.installed.append)

    def rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def parse(self):
        with patch.object(iOS, '_version', None), patch.object(module, 'device_info'), patch.object(module, 'logfunc'):
            headers, rows, source = module.ios_version_diagnostic_reports.__wrapped__(self.context())
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows], source.splitlines()

    def test_range_and_count_use_the_same_version_as_the_fallback(self):
        self.files.append(self.files[0])
        rows, source = self.parse()
        self.assertEqual(self.installed, ['17.1'])
        self.assertEqual([(r['iOS Version'], r['Build'], r['Report Count'], r['Used']) for r in rows],
                         [('17.1', '21B80', 2, 'Yes'), ('16.5', '20F66', 1, 'No')])
        self.assertEqual(rows[0]['Newest Report Time'], datetime(2024, 3, 1, tzinfo=timezone.utc))
        self.assertEqual(rows[0]['Oldest Report Time'], datetime(2024, 1, 2, 2, 4, 5, tzinfo=timezone.utc))
        self.assertEqual(rows[1]['Oldest Report Time'], datetime(2023, 12, 1, 17, tzinfo=timezone.utc))
        self.assertEqual(rows[0]['Newest Report'], self.rel(self.files[1]))
        self.assertEqual(rows[0]['Oldest Report'], self.rel(self.files[0]))
        self.assertCountEqual(source, self.files[:3])

    def test_only_dated_files_bound_the_range(self):
        folder = os.path.dirname(self.files[0])
        for version in ('17.1 (21B80)', '18.0'):
            self.files.append(self.write(folder, version + '.ips', {'os_version': 'iPhone OS ' + version}))
        rows, _ = self.parse()
        self.assertEqual(rows[0]['Report Count'], 3)
        self.assertEqual(rows[0]['Oldest Report Time'], datetime(2024, 1, 2, 2, 4, 5, tzinfo=timezone.utc))
        self.assertEqual(rows[-1]['iOS Version'], '18.0')
        self.assertEqual(rows[-1]['Oldest Report Time'], '')
        self.assertEqual(rows[-1]['Newest Report Time'], '')

    def test_analyticsd_under_an_app_cannot_supply_the_version(self):
        paths = module.__artifacts_v2__['ios_version_diagnostic_reports']['paths']
        for original in self.files[:3]:
            self.assertTrue(any(fnmatch.fnmatch(original, p) for p in paths))
        for suffix in ('db/analyticsd', 'var/db/analyticsd'):
            folder = os.path.join(self.root, 'private/var/mobile/Containers/Data/Application/X', suffix)
            path = self.write(folder, 'decoy.ips', {'os_version': 'iPhone OS 29.0',
                                                   'timestamp': '2027-01-02 03:04:05.00 +0000'})
            self.files.append(path)
        self.assertFalse(any(fnmatch.fnmatch(self.files[-2], p) for p in paths))
        rows, _ = self.parse()
        self.assertEqual(self.installed, ['17.1'])
        self.assertEqual(len(rows), 2)

    def test_the_index_still_reads_only_ips_files(self):
        _, rows, _ = reports.ips_reports.__wrapped__(self.context())
        self.assertEqual(sorted(row[1] for row in rows),
                         ['Analytics', 'JetsamEvent', 'rtcreportingd_messageLog', 'stacks'])

    def test_synced_reports_under_app_containers_are_excluded_and_retired_prefixes_work(self):
        paths = module.__artifacts_v2__['ios_version_diagnostic_reports']['paths']
        for valid in (
            'private/var/mobile/Library/Logs/CrashReporter/a.ips.ca.synced',
            'x/private/var/mobile/Library/Logs/CrashReporter/Retired/b.ips.ca.synced',
            'var/mobile/Library/Logs/CrashReporter/c.ips.ca.synced',
            'mobile/Library/Logs/CrashReporter/a.ips.ca.synced',
            'filesystem/mobile/Library/Logs/CrashReporter/Retired/d.ips.ca.synced',
        ):
            self.assertTrue(any(fnmatch.fnmatch(valid, p) for p in paths), valid)
        app_decoy = 'private/var/mobile/Containers/Data/Application/X/Library/Logs/CrashReporter/decoy.ips.ca.synced'
        self.assertFalse(any(fnmatch.fnmatch(app_decoy, p) for p in paths))

        for rel_dir in (
            'private/var/mobile/Containers/Data/Application/X/Library/Logs/CrashReporter',
            'private/var/mobile/Containers/Data/Application/X/mobile/Library/Logs/CrashReporter',
        ):
            self.files.append(self.write(
                os.path.join(self.root, *rel_dir.split('/')),
                'decoy.ips.ca.synced',
                {'os_version': 'iPhone OS 29.0', 'timestamp': '2027-01-02 03:04:05.00 +0000'},
            ))

        retired_dir = os.path.join(
            self.root, 'private', 'var', 'mobile', 'Library', 'Logs', 'CrashReporter', 'Retired'
        )
        self.files.append(self.write(
            retired_dir,
            'Analytics-Retired-2024-02-15-000000.ips.ca.synced',
            {'os_version': 'iPhone OS 17.1 (21B80)', 'timestamp': '2024-02-15 00:00:00.00 +0000'},
        ))

        rows, _ = self.parse()
        self.assertEqual(self.installed, ['17.1'])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['iOS Version'], '17.1')
        self.assertEqual(rows[0]['Report Count'], 3)
        self.assertEqual(rows[0]['Oldest Report Time'], datetime(2024, 1, 2, 2, 4, 5, tzinfo=timezone.utc))
        self.assertEqual(rows[0]['Newest Report Time'], datetime(2024, 3, 1, tzinfo=timezone.utc))


if __name__ == '__main__':
    unittest.main()
