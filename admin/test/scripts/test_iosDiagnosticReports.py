"""iOS Diagnostic Reports - OS Versions groups the reports by the OS version their metadata names.

The reports are synthetic, written to a temporary folder: a CrashReporter .ips report, an
Analytics-Journal .ips.ca.synced copy, an analyticsd report, a report naming no version, a
file without a metadata line and an AppleDouble twin. The index artifact keeps reading only
.ips files. The path patterns are checked with fnmatch against a real path and a decoy.
"""
import fnmatch
import json
import os
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.artifacts import iosDiagnosticReports as module


class IosOsVersionsTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        crash = os.path.join(self.root, 'private', 'var', 'mobile', 'Library', 'Logs', 'CrashReporter')
        analytics = os.path.join(self.root, 'private', 'var', 'db', 'analyticsd')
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
        return SimpleNamespace(get_files_found=lambda: self.files, get_relative_path=self.rel)

    def rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def test_versions_with_their_report_range_and_count(self):
        headers, rows, source = module.ips_os_versions.__wrapped__(self.context())
        self.assertEqual(headers, (('First Report Time', 'datetime'), ('Last Report Time', 'datetime'),
                                   'OS Version', 'Reports'))
        utc = timezone.utc
        self.assertEqual(rows, [
            (datetime(2023, 12, 1, 17, 0, tzinfo=utc), datetime(2023, 12, 1, 17, 0, tzinfo=utc),
             'iPhone OS 16.5 (20F66)', 1),
            (datetime(2024, 1, 2, 2, 4, 5, tzinfo=utc), datetime(2024, 3, 1, 0, 0, tzinfo=utc),
             'iPhone OS 17.1 (21B80)', 2),
        ])
        self.assertEqual(sorted(source.split('\n')), sorted(self.files[:3]))

    def test_a_version_without_a_time_is_listed_last(self):
        self.files.append(self.write(os.path.dirname(self.files[0]), 'x-2024-04-01-000000.ips',
                                     {'os_version': 'iPhone OS 18.0'}))
        _, rows, _ = module.ips_os_versions.__wrapped__(self.context())
        self.assertEqual(rows[-1], ('', '', 'iPhone OS 18.0', 1))

    def test_the_index_still_reads_only_ips_files(self):
        _, rows, _ = module.ips_reports.__wrapped__(self.context())
        kinds = sorted(row[1] for row in rows)
        self.assertEqual(kinds, ['Analytics', 'JetsamEvent', 'rtcreportingd_messageLog', 'stacks'])

    def test_the_path_patterns(self):
        real = 'x/private/var/mobile/Library/Logs/CrashReporter/JetsamEvent-2024-01-02-030405.ips'
        decoy = 'x/private/var/mobile/Library/Logs/CrashReporter.decoy/JetsamEvent-2024-01-02-030405.ips'
        for name, artifact in module.__artifacts_v2__.items():
            patterns = artifact['paths']
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)


if __name__ == '__main__':
    unittest.main()
