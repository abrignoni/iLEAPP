"""Synthetic checks for webkit_geolocation_sites: both store files, both date forms, owner and bad input."""
import os
import plistlib
import shutil
import tempfile
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import webkitGeolocationSites as module

SAFARI = 'AAAAAAAA-1111-2222-3333-444444444444'
OTHER = 'BBBBBBBB-1111-2222-3333-444444444444'
# 2024-01-01 00:00:00 UTC as seconds since 2001-01-01 UTC.
JAN_2024 = 725760000.0


class TestWebKitGeolocationSites(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, relative, value, raw=None):
        path = os.path.join(self.tmp, *relative.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as handle:
            handle.write(raw if raw is not None else plistlib.dumps(value, fmt=plistlib.PlistFormat.FMT_BINARY))
        return path

    def container(self, guid, bundle_id=None):
        root = f'private/var/mobile/Containers/Data/Application/{guid}'
        files = []
        if bundle_id:
            files.append(self.write(f'{root}/.com.apple.mobile_container_manager.metadata.plist',
                                    {'MCMMetadataIdentifier': bundle_id}))
        return root, files

    def run_module(self, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: os.path.relpath(p, self.tmp))
        with mock.patch.object(module, 'logfunc') as log:
            result = module.webkit_geolocation_sites.__wrapped__(context)
        return result, log

    def test_both_stores_owner_and_date_forms(self):
        root, files = self.container(SAFARI, 'com.example.browser')
        files.append(self.write(f'{root}/Library/WebKit/GeolocationSites.plist', {
            'https://allowed.test': {'ChallengeCount': 2, 'ChallengeDate': datetime(2024, 1, 2, 3, 4, 5)},
            'https://denied.test': {'ChallengeCount': -1, 'ChallengeDate': JAN_2024},
        }))
        other, more = self.container(OTHER)
        files += more
        files.append(self.write(f'{other}/Library/WebKit/GeolocationSitesV2.plist', {
            'host.test': {'ChallengeCount': 1, 'ChallengeDate': datetime(2023, 6, 1)},
        }))
        (headers, rows, source), _ = self.run_module(files)
        self.assertEqual(headers[0], ('Challenge Date', 'datetime'))
        self.assertEqual([r[1] for r in rows], ['host.test', 'https://denied.test', 'https://allowed.test'])
        v2, denied, allowed = rows
        self.assertEqual(v2[0].isoformat(), '2023-06-01T00:00:00+00:00')
        self.assertEqual(v2[2:], (1, '', '', 'GeolocationSitesV2.plist'))
        self.assertEqual(denied[0].isoformat(), '2024-01-01T00:00:00+00:00')
        self.assertEqual(denied[2], -1)
        self.assertEqual(allowed[0].isoformat(), '2024-01-02T03:04:05+00:00')
        self.assertEqual(allowed[2:], (2, '', 'com.example.browser', 'GeolocationSites.plist'))
        self.assertEqual(len(source.split('\n')), 2)

    def test_unreadable_store_is_logged_and_others_still_read(self):
        root, _ = self.container(SAFARI)
        bad = self.write(f'{root}/Library/WebKit/GeolocationSites.plist', None, raw=b'not a plist')
        other, _ = self.container(OTHER)
        good = self.write(f'{other}/Library/WebKit/GeolocationSites.plist',
                          {'https://a.test': {'ChallengeCount': 1, 'ChallengeDate': JAN_2024}})
        (_, rows, source), log = self.run_module([bad, good])
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, good)
        self.assertIn('could not read', log.call_args_list[0].args[0])

    def test_malformed_xml_date_is_logged_and_others_still_read(self):
        root, _ = self.container(SAFARI)
        bad = self.write(f'{root}/Library/WebKit/GeolocationSites.plist', None, raw=(
            b'<?xml version="1.0"?><plist version="1.0"><dict><key>https://a.test</key><dict>'
            b'<key>ChallengeDate</key><date>not-a-date</date></dict></dict></plist>'))
        other, _ = self.container(OTHER)
        good = self.write(f'{other}/Library/WebKit/GeolocationSitesV2.plist',
                          {'b.test': {'ChallengeCount': 1, 'ChallengeDate': JAN_2024}})
        (_, rows, source), log = self.run_module([bad, good])
        self.assertEqual([r[1] for r in rows], ['b.test'])
        self.assertEqual(source, good)
        self.assertIn('could not read', log.call_args_list[0].args[0])

    def test_missing_or_odd_fields_are_kept_as_stored(self):
        root, _ = self.container(SAFARI)
        path = self.write(f'{root}/Library/WebKit/GeolocationSites.plist', {
            'https://a.test': {'ChallengeCount': 'x'},
            'https://b.test': 'not a dict',
        })
        (_, rows, _), _ = self.run_module([path])
        by_site = {r[1]: r for r in rows}
        self.assertEqual(by_site['https://a.test'][0], '')
        self.assertEqual(by_site['https://a.test'][2], 'x')
        self.assertEqual(by_site['https://b.test'][2], '')


if __name__ == '__main__':
    unittest.main()
