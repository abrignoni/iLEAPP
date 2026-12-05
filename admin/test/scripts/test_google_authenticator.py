"""Synthetic Google Authenticator keychain and preferences."""
from datetime import datetime, timezone
from pathlib import Path
import base64
import plistlib
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts.artifacts import googleAuthenticator as ga

GROUP = 'TEAMID1234.com.google.Authenticator'
SECRET_A = bytes(range(20))
SECRET_B = bytes(range(20, 40))


def item(gena, data, labl='100000000000000000001', group=GROUP, service=ga.OTP_SERVICE,
         cdat='20240101120000.123456Z'):
    entry = {'agrp': group, 'svce': service, 'acct': 'unused', 'labl': labl, 'gena': gena.encode(),
             'cdat': cdat, 'mdat': cdat}
    if data is not None:
        entry['v_Data'] = data
    return entry


class TestGoogleAuthenticator(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.files = []
        self.context = SimpleNamespace(
            get_files_found=lambda: self.files,
            get_relative_path=lambda path: str(Path(path).relative_to(self.root / 'extraction')))

    def keychain(self, entries, name='keychain-backup.plist'):
        path = self.root / 'extraction' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(plistlib.dumps({'genp': entries}))
        self.files.append(str(path))
        return str(path)

    def prefs(self, entries, synced):
        path = self.root / 'extraction/Data/Application/A/Library/Preferences' / ga.PREFS_NAME
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(plistlib.dumps({'OTPKeychainEntriesDictionary': entries,
                                         'OTPLastSyncDateDictionary': synced}))
        self.files.append(str(path))

    def rows(self, artifact, keychain):
        with patch.object(ga, 'active_keychain_path', return_value=keychain):
            headers, rows, source = artifact.__wrapped__(self.context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row, strict=True)) for row in rows], source

    def test_keychain_and_preferences(self):
        keychain = self.keychain([
            item('otpauth://totp/alice%20one?deleted=NO&timestamp=1.5&uniqueID=AAA&issuer=Example', SECRET_A),
            item('otpauth://hotp/bob?digits=8&counter=7&uniqueID=BBB&deleted=YES', SECRET_B, labl=''),
            item('otpauth://totp/x?uniqueID=CCC', SECRET_A, service=ga.OTP_SERVICE + '.checkin'),
            item('otpauth://totp/x?uniqueID=DDD', SECRET_A, group='TEAMID1234.com.google.Other'),
        ])
        synced = datetime(2024, 3, 3, 8, 9, 10)
        self.prefs({'100000000000000000001': ['AAA', 'BBB', 'EEE']}, {'AAA': synced})
        rows, source = self.rows(ga.googleAuthenticatorAccounts, keychain)
        by_id = {row['Unique ID']: row for row in rows}
        self.assertEqual(sorted(by_id), ['AAA', 'BBB', 'EEE'])
        a = by_id['AAA']
        self.assertEqual((a['Issuer'], a['Label'], a['Type'], a['Digits'], a['Period'], a['Algorithm'], a['Counter']),
                         ('Example', 'alice one', 'totp', 'not stored', 'not stored', 'not stored', ''))
        self.assertEqual(a['Keychain Created'], datetime(2024, 1, 1, 12, 0, 0, 123456, tzinfo=timezone.utc))
        self.assertEqual(a['Last Sync'], synced.replace(tzinfo=timezone.utc))
        self.assertEqual((a['Entry Timestamp (as stored)'], a['Deleted (as stored)'], a['Secret Present']),
                         ('1.5', 'NO', 'Yes (20 bytes)'))
        b = by_id['BBB']
        self.assertEqual((b['Type'], b['Digits'], b['Counter'], b['Deleted (as stored)'], b['Account ID']),
                         ('hotp', '8', '7', 'YES', '100000000000000000001'))
        self.assertEqual(by_id['EEE']['Keychain Entry'], 'Not found in the keychain in use')
        self.assertNotIn(base64.b32encode(SECRET_A).decode().rstrip('='), repr(rows))
        self.assertEqual(source.split('\n'), [self.files[1], keychain])

        secrets, source = self.rows(ga.googleAuthenticatorSecrets, keychain)
        self.assertEqual([(r['Unique ID'], r['Secret (Base32)']) for r in secrets],
                         [('AAA', base64.b32encode(SECRET_A).decode().rstrip('=')),
                          ('BBB', base64.b32encode(SECRET_B).decode().rstrip('='))])
        self.assertEqual(source, keychain)

    def test_preferences_without_keychain(self):
        self.prefs({'NO_ACCOUNT': ['AAA']}, {})
        rows, source = self.rows(ga.googleAuthenticatorAccounts, None)
        self.assertEqual([(r['Account ID'], r['Unique ID'], r['Keychain Entry']) for r in rows],
                         [('NO_ACCOUNT', 'AAA', 'No keychain available')])
        self.assertEqual(source, self.files[0])
        self.assertEqual(self.rows(ga.googleAuthenticatorSecrets, None), ([], ''))

    def test_keychain_without_app_container(self):
        keychain = self.keychain([item('otpauth://totp/a?uniqueID=AAA', SECRET_A)], name='other.plist')
        rows, _ = self.rows(ga.googleAuthenticatorAccounts, keychain)
        self.assertEqual([(r['Unique ID'], r['Last Sync'], r['Keychain Entry']) for r in rows], [('AAA', '', 'Found')])

    def test_supplied_keychain_is_not_a_source(self):
        supplied = self.keychain([item('otpauth://totp/a?uniqueID=AAA', SECRET_A)], name='supplied.plist')
        self.files.remove(supplied)
        self.prefs({'100000000000000000001': ['AAA']}, {})
        rows, source = self.rows(ga.googleAuthenticatorAccounts, supplied)
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, self.files[0])
        secrets, source = self.rows(ga.googleAuthenticatorSecrets, supplied)
        self.assertEqual(len(secrets), 1)
        self.assertEqual(source, self.files[0])

    def test_damaged_input_keeps_healthy_entries(self):
        keychain = self.keychain([
            item('otpauth://[totp/broken?uniqueID=XXX&issuer=Bad', SECRET_B),
            item('https://totp/other?uniqueID=YYY&issuer=Bad', SECRET_B),
            item('otpauth://totp/a?uniqueID=AAA', SECRET_A),
        ], name='damaged.plist')
        path = self.root / 'extraction/Data/Application/A/Library/Preferences' / ga.PREFS_NAME
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'<?xml version="1.0"?><plist><dict><key>OTP')
        self.files.append(str(path))
        rows, _ = self.rows(ga.googleAuthenticatorAccounts, keychain)
        self.assertEqual(sorted(r['Unique ID'] for r in rows), ['', '', 'AAA'])
        for row in rows:
            if not row['Unique ID']:
                self.assertEqual((row['Issuer'], row['Label'], row['Type'], row['Secret Present']),
                                 ('', '', '', 'Yes (20 bytes)'))
        secrets, _ = self.rows(ga.googleAuthenticatorSecrets, keychain)
        self.assertEqual(len(secrets), 3)

    def test_keychain_time_forms(self):
        self.assertEqual(ga._keychain_time('20240202030405.6543217Z'),  # pylint: disable=protected-access
                         datetime(2024, 2, 2, 3, 4, 5, 654321, tzinfo=timezone.utc))
        self.assertEqual(ga._keychain_time('garbage'), 'garbage')  # pylint: disable=protected-access
        self.assertEqual(ga._keychain_time(''), '')  # pylint: disable=protected-access


    def log(self, text, container='A'):
        path = (self.root / 'extraction/Data/Application' / container
                / 'Library/Caches/com.google.Authenticator.log')
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode())
        self.files.append(str(path))

    def test_log_events(self):
        head = '2020-01-02 03:04:05.678 Authenticator[11:aa] [lvl=1] (unknown) '
        self.log(head + 'OTPAuthURLs saved in the keychain for accountID 100000000000000000001: (\n'
                 '        {\n        uniqueID = AAA;\n    },\n        {\n        uniqueID = BBB;\n    }\n)\n'
                 + head + 'UniqueIDs for accountID NO_ACCOUNT saved in NSUserDefaults: (\n    AAA,\n    BBB\n)\n'
                 + head + 'OTPAuthURLs loaded into the store for accountID NO_ACCOUNT: (\n)\n'
                 + 'afterclose\n'
                 + head + 'Something new happened\n'
                 + 'a stray line, not in any expected form\n'
                 + head + 'Another message\n'
                 + 'loneword\n\n')
        rows, source = self.rows(ga.googleAuthenticatorLog, None)
        self.assertEqual(source, self.files[0])
        self.assertEqual([(r['Event'], r['Account ID'], r['Unique ID'], r['Entries Listed'], r['Line']) for r in rows], [
            ('OTPAuthURLs saved in the keychain', '100000000000000000001', 'AAA', 2, 1),
            ('OTPAuthURLs saved in the keychain', '100000000000000000001', 'BBB', 2, 1),
            ('UniqueIDs saved in NSUserDefaults', 'NO_ACCOUNT', 'AAA', 2, 9),
            ('UniqueIDs saved in NSUserDefaults', 'NO_ACCOUNT', 'BBB', 2, 9),
            ('OTPAuthURLs loaded into the store', 'NO_ACCOUNT', '', 0, 13),
            ('afterclose', '', '', '', 15),
            ('Something new happened', '', '', '', 16),
            ('a stray line, not in any expected form', '', '', '', 17),
            ('Another message', '', '', '', 18),
            ('loneword', '', '', '', 19),
        ])
        self.assertEqual({r['Logged (as stored)'] for r in rows[:5]}, {'2020-01-02 03:04:05.678'})
        self.assertEqual(rows[5]['Logged (as stored)'], '')

    def test_log_rows_name_their_file(self):
        head = '2020-01-02 03:04:05.678 Authenticator[11:aa] [lvl=1] (unknown) '
        self.log(head + 'OTPAuthURLs loaded into the store for accountID NO_ACCOUNT: (\n    AAA\n)\n', 'A')
        self.log(head + 'OTPAuthURLs loaded into the store for accountID NO_ACCOUNT: (\n    BBB\n)\n', 'B')
        rows, source = self.rows(ga.googleAuthenticatorLog, None)
        self.assertEqual([(r['Unique ID'], r['Line'], r['Source File']) for r in rows], [
            ('AAA', 1, 'Data/Application/A/Library/Caches/com.google.Authenticator.log'),
            ('BBB', 1, 'Data/Application/B/Library/Caches/com.google.Authenticator.log'),
        ])
        self.assertEqual(source.split('\n'), self.files)

    def test_log_absent(self):
        rows, source = self.rows(ga.googleAuthenticatorLog, None)
        self.assertEqual((rows, source), ([], ''))

if __name__ == '__main__':
    unittest.main()
