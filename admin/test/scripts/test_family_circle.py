"""Family Sharing members: dates, flags, pending members, the purchase cache and files that cannot be read.

SYNTHETIC plists: the names, addresses and identifiers are made up.
"""
import os
import plistlib
import tempfile
import unittest
from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import familyCircle

MEMBER = {'member-first-name': 'Ana', 'member-last-name': 'Example', 'member-apple-id': 'ana@example.com',
          'member-appleID-aliases': ['a@example.com', 'b@example.com'], 'member-phone-numbers': '+15550100',
          'member-dsid': 11, 'member-join-date-epoch': 1600000000000, 'member-date-of-birth': -86400000,
          'member-type': 'ADULT', 'member-status': 'Accepted', 'member-is-organizer': True, 'is-me': False}


class FamilyCircleTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = temp.name
        self.files = []
        self.phone = 'one'

    def add(self, name, content):
        app = 'FamilyCircle' if name == 'CircleCache.plist' else 'com.apple.appstored'
        path = os.path.join(self.root, self.phone, 'Caches', app, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'wb') as file:
            file.write(content if isinstance(content, bytes) else plistlib.dumps(content))
        self.files.append(path)

    def circle(self, members, pending=()):
        self.add('CircleCache.plist', {'timestamp': datetime(2024, 1, 2, 3, 4, 5), 'circle': {
            'family-members': list(members), 'pending-members': list(pending)}})

    def run_module(self):
        context = SimpleNamespace(get_files_found=lambda: self.files)
        with mock.patch.object(familyCircle, 'logfunc') as log:
            headers, rows, source = familyCircle.familySharingMembers.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return ([dict(zip(names, row, strict=True)) for row in rows],
                ' '.join(str(c.args[0]) for c in log.call_args_list), source)

    def test_member_pending_member_and_purchase_sharing(self):
        self.circle([MEMBER], [{'member-dsid': 12, 'member-status': 'Pending', 'member-invite-email': 'x@example.com'}])
        self.add('JFamilyCircle.plist', {'circle': {'family': {'members': [
            {'ICloudDsid': 11, 'sharingPurchases': False}, {'ICloudDsid': 99, 'sharingPurchases': True}]}}})
        rows, logged, source = self.run_module()
        first, second = rows
        self.assertEqual(first['Join Date'], datetime(2020, 9, 13, 12, 26, 40, tzinfo=timezone.utc))
        self.assertEqual(first['Birth Date'], date(1969, 12, 31))
        self.assertEqual(first['Cache Timestamp'], datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc))
        self.assertEqual((first['Organizer'], first['This Account'], first['Child Account'], first['Shares Purchases']),
                         ('Yes', 'No', '', 'No'))
        self.assertEqual(first['Apple ID Aliases'], 'a@example.com, b@example.com')
        self.assertEqual((second['List'], second['Status'], second['Invite Email'], second['Shares Purchases']),
                         ('pending-members', 'Pending', 'x@example.com', ''))
        self.assertIn('1 member(s) only in JFamilyCircle.plist', logged)
        self.assertEqual(len(source.split('\n')), 2)

    def test_two_phones_do_not_share_purchase_settings(self):
        def purchases(value):
            self.add('JFamilyCircle.plist', {'circle': {'family': {'members': [
                {'ICloudDsid': 11, 'sharingPurchases': value}]}}})
        for phone, value in (('one', True), ('two', False), ('three', None)):
            self.phone = phone
            self.circle([MEMBER])
            if value is not None:
                purchases(value)
        rows, _, _ = self.run_module()
        self.assertEqual([row['Shares Purchases'] for row in rows], ['Yes', 'No', ''])

    def test_dates_that_are_not_dates(self):
        self.circle([{**MEMBER, 'member-join-date-epoch': 1, 'member-date-of-birth': 0},
                     {**MEMBER, 'member-join-date-epoch': 2 ** 63 - 1}, MEMBER])
        rows, logged, _ = self.run_module()
        self.assertEqual([bool(row['Join Date']) for row in rows], [False, False, True])
        self.assertEqual(rows[0]['Birth Date'], date(1970, 1, 1))
        self.assertIn('join date could not be converted', logged)

    def test_no_members_and_an_unreadable_file_are_logged(self):
        self.circle([])
        self.add('JFamilyCircle.plist', b'not a plist')
        rows, logged, _ = self.run_module()
        self.assertEqual(rows, [])
        self.assertIn('lists no members', logged)
        self.assertIn('could not read JFamilyCircle.plist', logged)
        self.assertNotIn(self.root, logged)

    def test_an_unreadable_circle_cache_is_not_reported_as_having_no_members(self):
        for content, expected in ((b'not a plist', 'could not read CircleCache.plist'),
                                  ({'timestamp': datetime(2024, 1, 2)}, 'has no circle entry')):
            with self.subTest(expected=expected):
                self.files = []
                self.add('CircleCache.plist', content)
                rows, logged, _ = self.run_module()
                self.assertEqual(rows, [])
                self.assertIn(expected, logged)
                self.assertNotIn('lists no members', logged)

    def test_records_without_a_dsid_are_not_joined(self):
        self.circle([], [{'member-status': 'Pending'}])
        self.add('JFamilyCircle.plist', {'circle': {'family': {'members': [{'sharingPurchases': True}]}}})
        rows, _, _ = self.run_module()
        self.assertEqual([row['Shares Purchases'] for row in rows], [''])


if __name__ == '__main__':
    unittest.main()
