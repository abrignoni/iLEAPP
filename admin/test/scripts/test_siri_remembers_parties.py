"""Siri Remembers - Messages and Calls show the stored sender and recipient in their own columns.

Owner is a label for the device's side only. The other party is blank when nothing is stored.

The database here is synthetic: a few tables with the names and columns the module
reads, and made-up handles and names.
"""
import os
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import SiriRemembers  # pylint: disable=wrong-import-position

MESSAGES = 'com.apple.MobileSMS'
SNAPCHAT = 'com.toyopagroup.picaboo'
INSTAGRAM = 'com.burbn.instagram'
SIGNAL = 'org.whispersystems.signal'
OTHER = 'com.example.chat'
APPS = (MESSAGES, SNAPCHAT, INSTAGRAM, SIGNAL, OTHER)
SENT, RECEIVED = OUTGOING, INCOMING = 1, 2

SCHEMA = '''
CREATE TABLE domains (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE verbs (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE apps (id INTEGER PRIMARY KEY, bundle_id TEXT);
CREATE TABLE groups (id INTEGER PRIMARY KEY);
CREATE TABLE parameter_names (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE entities (id INTEGER PRIMARY KEY, uuid TEXT, tokens TEXT);
CREATE TABLE intent_entities (intent_id INTEGER, entity_id INTEGER, parameter_name_id INTEGER,
                              PRIMARY KEY(intent_id, entity_id));
CREATE TABLE intents (id INTEGER PRIMARY KEY, uuid TEXT, dkevent_uuid TEXT, group_id INTEGER,
                      domain_id INTEGER, verb_id INTEGER, app_id INTEGER, direction INTEGER,
                      donated_by_siri INTEGER, start_date INTEGER, duration_seconds INTEGER);
INSERT INTO domains VALUES (1, 'Messages'), (2, 'Calls');
INSERT INTO verbs VALUES (1, 'SendMessage');
INSERT INTO parameter_names VALUES (1, 'recipients'), (2, 'recipientHandles'), (3, 'sender'),
                                   (4, 'senderHandle'), (5, 'speakableGroupName'),
                                   (6, 'contacts'), (7, 'contactHandles');
'''
PARAMETERS = {'recipients': 1, 'recipientHandles': 2, 'sender': 3, 'senderHandle': 4,
              'speakableGroupName': 5, 'contacts': 6, 'contactHandles': 7}
PARTY_COLUMNS = ('Recipient', 'Recipient Handle', 'Sender', 'Sender Handle')
BOTH_HANDLES = (('recipientHandles', 'handle-of-recipient'), ('senderHandle', 'handle-of-sender'),
                ('speakableGroupName', 'group'))


class SiriRemembersParties(unittest.TestCase):

    def _rows(self, messages, artifact=SiriRemembers.siriRemembersMessages, domain=1, by_siri=0):
        """The report rows, as dicts, for (app, direction, ((parameter, value), ...)) intents."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'siriremembers.sqlite3')
            database = sqlite3.connect(path)
            database.executescript(SCHEMA)
            entity = 0
            for number, (app, direction, values) in enumerate(messages, 1):
                database.execute('INSERT INTO apps VALUES (?, ?)', (number, app))
                database.execute('INSERT INTO intents VALUES (?, ?, ?, 1, ?, 1, ?, ?, ?, ?, 0)',
                                 (number, f'intent-{number}', f'{app}:record-{number}', domain, number,
                                  direction, by_siri, 1700000000 + number * 60))
                for parameter, value in values:
                    entity += 1
                    database.execute('INSERT INTO entities VALUES (?, ?, ?)',
                                     (entity, value, f'{value} tokens'))
                    database.execute('INSERT INTO intent_entities VALUES (?, ?, ?)',
                                     (number, entity, PARAMETERS[parameter]))
            database.commit()
            database.close()
            context = SimpleNamespace(get_files_found=lambda: [path],
                                      get_relative_path=os.path.basename)
            headers, rows, _ = artifact.__wrapped__(context)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def _calls(self, direction, values, by_siri=0):
        """The four party cells of one call."""
        row, = self._rows([(OTHER, direction, values)], SiriRemembers.siriRemembersCalls, 2, by_siri)
        return tuple(row[column] for column in PARTY_COLUMNS)

    def test_each_stored_handle_is_in_its_own_column_for_every_app_and_direction(self):
        messages = [(app, direction, BOTH_HANDLES) for app in APPS for direction in (SENT, RECEIVED)]
        rows = self._rows(messages)
        self.assertEqual(len(rows), len(messages))
        for (app, direction, _), row in zip(messages, rows):
            with self.subTest(app=app, direction=direction):
                self.assertEqual(row['Recipient Handle'], 'handle-of-recipient')
                self.assertEqual(row['Sender Handle'], 'handle-of-sender')

    def test_signal_sender_name_follows_the_direction(self):
        sent, received = self._rows([(SIGNAL, SENT, BOTH_HANDLES), (SIGNAL, RECEIVED, BOTH_HANDLES)])
        self.assertEqual((sent['Recipient'], sent['Sender']), ('handle-of-recipient', 'Owner'))
        self.assertEqual((received['Recipient'], received['Sender']), ('Owner', 'handle-of-sender'))

    def test_the_group_name_is_not_shown_as_a_handle(self):
        group = (('speakableGroupName', 'group'),)
        for row in self._rows([(app, direction, group) for app in APPS for direction in (SENT, RECEIVED)]):
            with self.subTest(app=row['Application Bundle ID'], direction=row['Direction']):
                sent = row['Direction'] == 'Sent'
                self.assertEqual(row['Recipient Handle'], '' if sent else 'Owner')
                self.assertEqual(row['Sender Handle'], 'Owner' if sent else '')

    def test_a_message_with_nothing_stored_has_a_blank_other_party(self):
        rows = self._rows([(app, direction, ()) for app in APPS for direction in (SENT, RECEIVED)])
        self.assertEqual(len(rows), 2 * len(APPS))
        for row in rows:
            with self.subTest(app=row['Application Bundle ID'], direction=row['Direction']):
                self.assertEqual(tuple(row[column] for column in PARTY_COLUMNS),
                                 ('', '', 'Owner', 'Owner') if row['Direction'] == 'Sent'
                                 else ('Owner', 'Owner', '', ''))

    def test_a_name_stored_for_the_device_side_of_a_message_is_shown(self):
        both = (('recipients', 'recipient'), ('sender', 'sender'))
        for row in self._rows([(OTHER, SENT, both), (OTHER, RECEIVED, both)]):
            with self.subTest(direction=row['Direction']):
                self.assertEqual((row['Recipient'], row['Sender']), ('recipient tokens', 'sender tokens'))

    def test_every_recipient_handle_is_shown_in_stored_order(self):
        row, = self._rows([(MESSAGES, SENT, (('recipientHandles', 'second@example.com'),
                                             ('recipientHandles', 'first@example.com')))])
        self.assertEqual(row['Recipient Handle'], 'second@example.com, first@example.com')

    def test_the_other_party_of_a_call_is_what_is_stored_or_blank(self):
        name, handle = ('contacts', 'person'), ('contactHandles', 'handle')
        for values, party in (((name, handle), ('person tokens', 'handle')), ((name,), ('person tokens', '')),
                              ((handle,), ('', 'handle')), ((), ('', ''))):
            with self.subTest(stored=[parameter for parameter, _ in values]):
                self.assertEqual(self._calls(OUTGOING, values), party + ('Owner', 'Owner'))
                self.assertEqual(self._calls(INCOMING, values), ('Owner', 'Owner') + party)

    def test_a_direction_0_call_names_the_contact_only_when_donated_by_siri(self):
        stored = (('contacts', 'person'), ('contactHandles', 'handle'))
        self.assertEqual(self._calls(0, stored), ('', '', '', ''))
        self.assertEqual(self._calls(0, stored, by_siri=1), ('person tokens', 'handle', 'Owner', 'Owner'))


if __name__ == '__main__':
    unittest.main()
