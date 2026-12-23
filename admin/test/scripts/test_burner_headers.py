"""Burner artifacts name their columns after what the store holds.

The store is synthetic. ZMESSAGE holds calls and incoming messages as well as sent ones, so its
ZDATECREATED column is reported as Created and not as a sent time.
"""
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import burner  # pylint: disable=wrong-import-position

# The columns the module reads from a store whose ZBURNER table links to ZUSER.
SCHEMA = '''
CREATE TABLE ZUSER (Z_PK INTEGER PRIMARY KEY, ZDATECREATED, ZPHONENUMBER, ZCOUNTRYCODE, ZTOTALNUMBERBURNERS,
    ZDNDENABLED, ZVOICEMAILURL, ZUSERID);
CREATE TABLE ZBURNER (Z_PK INTEGER PRIMARY KEY, ZUSER, ZIMAGE, ZPHONENUMBER, ZNAME, ZDATECREATED, ZEXPIRATIONDATE,
    ZNOTIFICATIONS, ZCALLERIDENABLED, ZUSESIP, ZAUTOREPLYACTIVE, ZAUTOREPLYTEXT, ZREMAININGMINUTES, ZTOTALMINUTES,
    ZREMAININGTEXTS, ZTOTALTEXTS, ZBURNERID);
CREATE TABLE ZCONTACT (Z_PK INTEGER PRIMARY KEY, ZPHONENUMBER, ZNAME, ZVERIFIED, ZBLOCKED, ZMUTED, ZIMAGE,
    ZTHUMBNAIL, ZIMAGEURL, ZTHUMBNAILURL, ZCONTACTID);
CREATE TABLE ZCONTACTPHONENUMBER (Z_PK INTEGER PRIMARY KEY, ZCONTACT, ZPHONENUMBERLABEL, ZPHONENUMBER);
CREATE TABLE ZCONTACTNOTE (Z_PK INTEGER PRIMARY KEY, ZCONTACT, ZNOTEVALUE);
CREATE TABLE ZMESSAGETHREAD (Z_PK INTEGER PRIMARY KEY, ZCONTACT, ZMESSAGETHREADID);
CREATE TABLE ZMESSAGE (Z_PK INTEGER PRIMARY KEY, ZMESSAGETHREAD, ZDATECREATED, ZDIRECTION, ZREAD, ZSTATE, ZTYPE,
    ZBODY, ZLOCALASSETURL, ZLOCALTHUMBNAILURL, ZASSETURL, ZVOICEMAILURL, ZMESSAGEID, ZBURNERID);
INSERT INTO ZUSER VALUES (1, 700000000, '+13055550100', 'US', 1, 1, NULL, 'user-1');
INSERT INTO ZBURNER (Z_PK, ZUSER, ZPHONENUMBER, ZBURNERID) VALUES (1, 1, '+13055550101', 'burner-1');
INSERT INTO ZCONTACT (Z_PK, ZPHONENUMBER, ZNAME) VALUES (1, '+13055550102', 'Synthetic Contact');
INSERT INTO ZMESSAGETHREAD VALUES (1, 1, 'thread-1');
INSERT INTO ZMESSAGE (Z_PK, ZMESSAGETHREAD, ZDATECREATED, ZDIRECTION, ZREAD, ZSTATE, ZTYPE, ZBODY, ZBURNERID)
    VALUES (1, 1, 700000000.5, 1, 1, 1, 2, 'synthetic', 'burner-1'), (2, 1, 700000060.5, 1, 1, 4, 1, NULL, 'burner-1');
'''


class BurnerHeadersTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = Path(temp.name) / 'Phoenix.sqlite'
        with sqlite3.connect(self.store) as conn:
            conn.executescript(SCHEMA)
        conn.close()

    def _run(self, name):
        context = SimpleNamespace(get_files_found=lambda: [str(self.store)], get_relative_path=lambda p: p)
        headers, rows, _ = getattr(burner, name).__wrapped__(context)
        return [dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], row)) for row in rows]

    def test_an_incoming_message_and_a_missed_call_have_a_created_time(self):
        rows = self._run('get_burner_messages')
        self.assertEqual([(r['Direction'], r['Message type']) for r in rows], [('Incoming', 'Text'), ('Incoming', 'Call')])
        view = burner.__artifacts_v2__['get_burner_messages']['data_views']['conversation']
        self.assertEqual(view['timeColumn'], 'Created')
        self.assertEqual(rows[0]['Created'], datetime(2023, 3, 8, 20, 26, 40, tzinfo=timezone.utc))
        self.assertNotIn('Sent', rows[0])

    def test_account_contact_and_number_columns(self):
        self.assertEqual(self._run('get_burner_accounts')[0]['Do not disturb'], 'On')
        self.assertEqual(self._run('get_burner_contacts')[0]['Name'], 'Synthetic Contact')
        number = self._run('get_burner_numbers')[0]
        self.assertEqual((number['Burner number'], number['Account phone number']), ('+13055550101', '+13055550100'))


if __name__ == '__main__':
    unittest.main()
