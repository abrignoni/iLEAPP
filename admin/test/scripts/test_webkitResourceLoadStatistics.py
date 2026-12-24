"""The WebKit statistics artifacts read full_browsing_session_resourceLog.plist, the file the WebKit source at
tag Safari-606.1.36 writes: its browsingStatistics entries, the seven named origin lists and operatingDates.

The plists are synthetic, written to a temporary folder. The path patterns the proposal added are
checked with fnmatch, with a decoy.
"""
import fnmatch
import json
import plistlib
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from scripts.artifacts import webkitResourceLoadStatistics as module
from scripts.context import Context

ENTRY = {
    'PrevalentResourceOrigin': 'example.invalid', 'lastSeen': 1700000000.0, 'mostRecentUserInteraction': 0.0,
    'hadUserInteraction': False, 'isPrevalentResource': True, 'isVeryPrevalentResource': False,
    'grandfathered': False, 'dataRecordsRemoved': 2, 'timesAccessedAsFirstPartyDueToUserInteraction': 1,
    'timesAccessedAsFirstPartyDueToStorageAccessAPI': 0,
    'subresourceUnderTopFrameOrigins': [{'origin': 'cdn.example.invalid'}],
    'topFrameUniqueRedirectsTo': [{'origin': 'other.invalid'}],
}


class ResourceLogTest(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def plist(self, content):
        path = (self.root / 'private/var/mobile/Containers/Data/Application/APP/Library/WebKit/WebsiteData'
                / 'ResourceLoadStatistics/full_browsing_session_resourceLog.plist')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else plistlib.dumps(content))
        return path

    def run_artifact(self, name, files):
        Context.clear()
        Context.set_data_folder(str(self.root))
        Context.set_files_found([str(path) for path in files])
        Context.set_artifact_info(module.__artifacts_v2__[name])
        with mock.patch.object(module, 'logfunc') as log:
            result = getattr(module, name).__wrapped__(Context)
        headers = [column[0] if isinstance(column, tuple) else column for column in result.headers]
        rows = list(result) if result else []
        return [dict(zip(headers, row)) for row in rows], log

    def test_an_entry_gives_an_observed_domain_row(self):
        path = self.plist({'browsingStatistics': [ENTRY, 'not an entry'], 'version': 11})
        (row,), _ = self.run_artifact('webkit_observed_domains', [path])
        self.assertEqual(row['Domain'], 'example.invalid')
        self.assertEqual(row['Last Seen'], datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc))
        self.assertIsNone(row['Most Recent User Interaction'])
        self.assertIsNone(row['Domain ID'])
        self.assertEqual((row['Is Prevalent'], row['Data Records Removed'],
                          row['First Party Accesses Due To User Interaction']), (True, 2, 1))
        self.assertEqual(json.loads(row['Stored Values'])['mostRecentUserInteraction'], 0.0)
        self.assertFalse(row['Source File'].startswith(str(self.root)))

    def test_each_listed_origin_gives_a_relationship_row(self):
        path = self.plist({'browsingStatistics': [ENTRY]})
        rows, _ = self.run_artifact('webkit_domain_relationships', [path])
        self.assertEqual([(r['Relationship Table'], r['Domain 1'], r['Domain 2'], r['Last Updated'],
                           r['Resolved Domain Fields']) for r in rows], [
            ('subresourceUnderTopFrameOrigins', 'example.invalid', 'cdn.example.invalid', None, ''),
            ('topFrameUniqueRedirectsTo', 'example.invalid', 'other.invalid', None, ''),
        ])

    def test_the_domain_form_of_the_plist_is_read(self):
        path = self.plist({'browsingStatistics': [{
            'PrevalentResourceDomain': 'example.invalid', 'lastSeen': 1700000000.0,
            'subframeUnderTopFrameDomains': [{'domain': 'top.invalid'}],
            'topFrameLinkDecorationsFrom': [{'domain': 'from.invalid'}, {'domain': ''}, {'domain': 5}],
        }], 'version': 16})
        (row,), _ = self.run_artifact('webkit_observed_domains', [path])
        self.assertEqual(row['Domain'], 'example.invalid')
        rows, _ = self.run_artifact('webkit_domain_relationships', [path])
        self.assertEqual([(r['Relationship Table'], r['Domain 1 Field'], r['Domain 1'], r['Domain 2 Field'],
                           r['Domain 2']) for r in rows], [
            ('subframeUnderTopFrameDomains', 'PrevalentResourceDomain', 'example.invalid', 'domain', 'top.invalid'),
            ('topFrameLinkDecorationsFrom', 'PrevalentResourceDomain', 'example.invalid', 'domain', 'from.invalid'),
        ])

    def test_an_unreadable_plist_is_logged_and_gives_no_rows(self):
        path = self.plist(b'not a plist')
        rows, log = self.run_artifact('webkit_observed_domains', [path])
        self.assertEqual(rows, [])
        self.assertTrue(log.call_args.args[0].startswith('Could not read WebKit statistics'))

    def test_a_store_that_is_not_sqlite_is_logged_with_its_sqlite_result_code(self):
        path = self.root / 'private/var/mobile/Library/WebKit/WebsiteData/ResourceLoadStatistics/observations.db'
        path.parent.mkdir(parents=True)
        path.write_bytes(b'not a database, but long enough to have a header' * 4)
        rows, log = self.run_artifact('webkit_observed_domains', [path])
        self.assertEqual(rows, [])
        self.assertTrue(log.call_args.args[0].endswith('DatabaseError (SQLITE_NOTADB)'), log.call_args.args[0])

    def test_a_list_item_without_an_origin_gives_no_relationship(self):
        path = self.plist({'browsingStatistics': [dict(ENTRY, subframeUnderTopFrameOrigins=[{'count': 1}, {'origin': ''}],
                                                        other=[{'origin': 'not.a.named.list.invalid'}])]})
        rows, _ = self.run_artifact('webkit_domain_relationships', [path])
        self.assertEqual([r['Relationship Table'] for r in rows],
                         ['subresourceUnderTopFrameOrigins', 'topFrameUniqueRedirectsTo'])

    def test_operating_dates_of_the_plist_are_days(self):
        path = self.plist({'operatingDates': [{'date': 1699920000.0}, {'date': 'x'}, 'not an entry']})
        rows, _ = self.run_artifact('webkit_operating_dates', [path])
        self.assertEqual([(r['Operating Date'], r['Year'], r['Date Status']) for r in rows],
                         [('2023-11-14', None, 'Valid'), (None, None, 'Invalid stored date')])

    def test_off_midnight_and_non_finite_operating_dates_are_invalid(self):
        path = self.plist({
            'operatingDates': [
                {'date': 1699920000.0},
                {'date': 1699920000.0 + 3600},
                {'date': 1699920000.5},
                {'date': float('inf')},
                {'date': True},
            ]
        })
        rows, _ = self.run_artifact('webkit_operating_dates', [path])
        self.assertEqual([(r['Operating Date'], r['Date Status']) for r in rows], [
            ('2023-11-14', 'Valid'),
            (None, 'Invalid stored date'),
            (None, 'Invalid stored date'),
            (None, 'Invalid stored date'),
            (None, 'Invalid stored date'),
        ])
        self.assertEqual(json.loads(rows[1]['Stored Values'])['date'], 1699923600.0)
        self.assertEqual(json.loads(rows[2]['Stored Values'])['date'], 1699920000.5)
        self.assertEqual(json.loads(rows[3]['Stored Values'])['date'], 'inf')
        self.assertIs(json.loads(rows[4]['Stored Values'])['date'], True)

    def test_a_zero_or_negative_operating_date_is_invalid(self):
        path = self.plist({'operatingDates': [{'date': 0.0}, {'date': -86400.0}, {'date': 0}, {'date': 86400.0}]})
        rows, _ = self.run_artifact('webkit_operating_dates', [path])
        self.assertEqual([(r['Operating Date'], r['Date Status']) for r in rows],
                         [(None, 'Invalid stored date')] * 3 + [('1970-01-02', 'Valid')])
        self.assertEqual([json.loads(r['Stored Values'])['date'] for r in rows], [0.0, -86400.0, 0, 86400.0])

    def test_authors_keep_the_original_credit(self):
        for name, artifact in module.__artifacts_v2__.items():
            self.assertEqual(artifact['author'], '@ForensikITGmbH, @G33KF, Claude', name)

    def test_the_path_patterns(self):
        full = ('/private/var/mobile/Containers/Data/Application/APP/Library/WebKit/WebsiteData/'
                'ResourceLoadStatistics/full_browsing_session_resourceLog.plist')
        decoy = full.replace('ResourceLoadStatistics/', 'Other/')
        for name in ('webkit_observed_domains', 'webkit_domain_relationships'):
            paths = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(full, p) for p in paths), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in paths), name)


if __name__ == '__main__':
    unittest.main()
