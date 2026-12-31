"""callHistoryGroupCall: one row per call and per interaction. Synthetic stores only."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import callHistoryGroupCall as module

COCOA_TIME = 700000000


def run(function, db):
    context = SimpleNamespace(get_files_found=lambda: [str(db)], get_relative_path=str)
    _, rows, _ = function.__wrapped__(context)
    return rows


def interaction_rows(contacts, interactions, recipients):
    """Rows for (pk, bundle id, direction, sender, recipient count) interactions."""
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / 'interactionC.db'
        conn = sqlite3.connect(db)
        conn.executescript(
            'CREATE TABLE ZINTERACTIONS (Z_PK INTEGER PRIMARY KEY, ZSTARTDATE TIMESTAMP, '
            'ZENDDATE TIMESTAMP, ZBUNDLEID VARCHAR, ZDIRECTION INTEGER, ZSENDER INTEGER, '
            'ZRECIPIENTCOUNT INTEGER);'
            'CREATE TABLE ZCONTACTS (Z_PK INTEGER PRIMARY KEY, ZDISPLAYNAME VARCHAR, ZIDENTIFIER VARCHAR);'
            'CREATE TABLE Z_2INTERACTIONRECIPIENT (Z_2RECIPIENTS INTEGER, Z_3INTERACTIONRECIPIENT INTEGER);')
        conn.executemany('INSERT INTO ZCONTACTS VALUES (?, ?, ?)', contacts)
        for pk, bundle_id, direction, sender, count in interactions:
            conn.execute('INSERT INTO ZINTERACTIONS VALUES (?, ?, ?, ?, ?, ?, ?)',
                         (pk, COCOA_TIME + pk, COCOA_TIME + pk + 60, bundle_id, direction, sender, count))
        conn.executemany('INSERT INTO Z_2INTERACTIONRECIPIENT VALUES (?, ?)', recipients)
        conn.commit()
        conn.close()
        return run(module.callHistoryInteractionC, db)


def call_rows(handle_column, call_count, participants):
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / 'CallHistory.storedata'
        conn = sqlite3.connect(db)
        conn.executescript(
            'CREATE TABLE ZCALLRECORD (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, ZDURATION FLOAT, '
            'ZSERVICE_PROVIDER VARCHAR, ZCALLTYPE INTEGER, ZORIGINATED INTEGER, ZANSWERED INTEGER, '
            'ZFACE_TIME_DATA INTEGER, ZDISCONNECTED_CAUSE INTEGER, ZISO_COUNTRY_CODE VARCHAR, '
            'ZLOCATION VARCHAR);'
            'CREATE TABLE ZHANDLE (Z_PK INTEGER PRIMARY KEY, ZVALUE VARCHAR);'
            f'CREATE TABLE Z_2REMOTEPARTICIPANTHANDLES (Z_2REMOTEPARTICIPANTCALLS INTEGER, {handle_column} INTEGER);'
            "INSERT INTO ZHANDLE VALUES (1, '+15550100'), (2, '+15550101'), (3, '+15550100'), (4, NULL);")
        for pk in range(1, call_count + 1):
            conn.execute("INSERT INTO ZCALLRECORD VALUES (?, ?, 5.0, 'com.apple.Telephony', 1, 0, 1, NULL, 0, 'us', NULL)",
                         (pk, COCOA_TIME + pk))
        conn.executemany('INSERT INTO Z_2REMOTEPARTICIPANTHANDLES VALUES (?, ?)', participants)
        conn.commit()
        conn.close()
        return run(module.callHistoryGroupCall, db)


class TestHeaders(unittest.TestCase):
    def test_each_report_names_its_own_times_and_identifiers(self):
        with tempfile.TemporaryDirectory() as temp:
            headers = {}
            for function, name, schema in (
                    (module.callHistoryGroupCall, 'CallHistory.storedata',
                     'CREATE TABLE ZCALLRECORD (Z_PK, ZDATE, ZDURATION, ZSERVICE_PROVIDER, ZCALLTYPE, ZORIGINATED, '
                     'ZANSWERED, ZFACE_TIME_DATA, ZDISCONNECTED_CAUSE, ZISO_COUNTRY_CODE, ZLOCATION);'
                     'CREATE TABLE ZHANDLE (Z_PK, ZVALUE); CREATE TABLE Z_2REMOTEPARTICIPANTHANDLES '
                     '(Z_2REMOTEPARTICIPANTCALLS, Z_4REMOTEPARTICIPANTHANDLES);'),
                    (module.callHistoryInteractionC, 'interactionC.db',
                     'CREATE TABLE ZINTERACTIONS (Z_PK, ZSTARTDATE, ZENDDATE, ZBUNDLEID, ZDIRECTION, ZSENDER, '
                     'ZRECIPIENTCOUNT); CREATE TABLE ZCONTACTS (Z_PK, ZDISPLAYNAME, ZIDENTIFIER);'
                     'CREATE TABLE Z_2INTERACTIONRECIPIENT (Z_2RECIPIENTS, Z_3INTERACTIONRECIPIENT);')):
                db = Path(temp) / name
                conn = sqlite3.connect(db)
                conn.executescript(schema)
                conn.close()
                headers[name] = function.__wrapped__(SimpleNamespace(get_files_found=lambda db=db: [str(db)]))[0]
        calls, interactions = headers['CallHistory.storedata'], headers['interactionC.db']
        self.assertEqual(calls[:2], (('Call Date/Time', 'datetime'), ('Call End Date/Time', 'datetime')))
        self.assertEqual(calls[5], ('Participant Handles', 'phonenumber'))
        self.assertEqual(interactions[:2], (('Interaction Start', 'datetime'), ('Interaction End', 'datetime')))
        self.assertEqual(interactions[5], ('Phone Number', 'phonenumber'))


class TestInteractions(unittest.TestCase):
    CONTACTS = [(1, 'Sender One', '+15550100'), (2, 'Sender Two', '+15550101'), (3, None, '+15550102')]

    def test_incoming_interactions_with_only_a_sender_each_keep_a_row_and_show_it(self):
        rows = interaction_rows(self.CONTACTS, [(1, 'com.apple.InCallService', 0, 1, 0),
                                                (2, 'com.apple.InCallService', 0, 2, 0),
                                                (3, 'com.apple.facetime', 0, 1, 0)], [])
        self.assertEqual([(r[2], r[3], r[4], r[5], r[6]) for r in rows],
                         [('com.apple.InCallService', 'Incoming', 'Sender One', '+15550100', 0),
                          ('com.apple.InCallService', 'Incoming', 'Sender Two', '+15550101', 0),
                          ('com.apple.facetime', 'Incoming', 'Sender One', '+15550100', 0)])
        self.assertEqual(len({r[0] for r in rows}), 3)

    def test_recipients_are_shown_when_the_interaction_has_them(self):
        rows = interaction_rows(self.CONTACTS, [(1, 'com.apple.InCallService', 1, None, 1),
                                                (2, 'com.apple.InCallService', 0, None, 1),
                                                (3, 'com.apple.InCallService', 0, 1, 2)],
                                [(3, 1), (3, 2), (2, 3), (3, 3)])
        self.assertEqual([(r[3], r[4], r[6]) for r in rows],
                         [('Outgoing', None, 'Direct Call'), ('Incoming', None, 'Direct Call'),
                          ('Incoming', 'Sender Two', 'Group Call - 2 other parties')])
        self.assertEqual([sorted(r[5].split(', ')) for r in rows],
                         [['+15550102'], ['+15550102'], ['+15550101', '+15550102']])

    def test_outgoing_interactions_without_a_recipient_stay_blank_and_separate(self):
        rows = interaction_rows(self.CONTACTS, [(1, 'com.apple.FaceTime', 1, None, 0),
                                                (2, 'com.apple.FaceTime', 1, 1, 0)], [])
        self.assertEqual([(r[3], r[4], r[5]) for r in rows], [('Outgoing', None, None)] * 2)

    def test_a_missing_sender_contact_leaves_that_row_blank_and_keeps_the_others(self):
        rows = interaction_rows(self.CONTACTS, [(1, 'com.apple.mobilephone', 0, 99, 0),
                                                (2, 'com.apple.mobilephone', 0, 2, 0)], [])
        self.assertEqual([(r[4], r[5]) for r in rows], [(None, None), ('Sender Two', '+15550101')])


class TestCalls(unittest.TestCase):
    def test_calls_without_a_participant_each_keep_a_row(self):
        for column in ('Z_3REMOTEPARTICIPANTHANDLES', 'Z_4REMOTEPARTICIPANTHANDLES'):
            with self.subTest(column=column):
                rows = call_rows(column, 4, [(3, 1), (4, 1), (4, 2)])
                self.assertEqual([(r[5], r[6]) for r in rows[:3]],
                                 [(None, None), (None, None), ('+15550100', 'Direct Call')])
                self.assertEqual(sorted(rows[3][5].split(', ')), ['+15550100', '+15550101'])
                self.assertEqual(rows[3][6], 'Group Call - 2 other parties')

    def test_a_repeated_handle_counts_once_and_stays_listed(self):
        for column in ('Z_3REMOTEPARTICIPANTHANDLES', 'Z_4REMOTEPARTICIPANTHANDLES'):
            with self.subTest(column=column):
                rows = call_rows(column, 4, [(1, 1), (1, 3), (2, 1), (2, 2), (2, 3), (3, 4), (4, 1), (4, 4)])
                self.assertEqual([r[6] for r in rows],
                                 ['Direct Call', 'Group Call - 2 other parties', 'Direct Call',
                                  'Group Call - 2 other parties'])
                self.assertEqual(rows[0][5], '+15550100, +15550100')
                self.assertIsNone(rows[2][5])


if __name__ == '__main__':
    unittest.main()
