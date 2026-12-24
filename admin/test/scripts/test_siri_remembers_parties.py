"""Siri Remembers - Messages and Calls show the stored sender and recipient in their own columns.

Owner is a label for the device's side only. The other party is blank when nothing is stored.
The group name has its own column, rows that share a second all stay, and records that only
siriremembers2.sqlite3 holds are added once.

The databases here are synthetic: a few tables with the names and columns the module
reads, and made-up handles and names.
"""
import json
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

    def test_the_group_name_has_its_own_column_for_every_app(self):
        rows = self._rows([(app, direction, BOTH_HANDLES) for app in APPS for direction in (SENT, RECEIVED)]
                          + [(OTHER, SENT, ())])
        self.assertEqual([row['Group or Conversation Name'] for row in rows], ['group tokens'] * 10 + [''])


SECOND_SCHEMA = '''
CREATE TABLE entities (rowid INTEGER PRIMARY KEY, id TEXT NOT NULL, type TEXT NOT NULL, fields TEXT NOT NULL);
CREATE TABLE interactionEntities (interactionRowid INTEGER, entityRowid INTEGER, parameter TEXT COLLATE NOCASE,
                                  PRIMARY KEY (interactionRowid, entityRowid));
CREATE TABLE interactions (rowid INTEGER PRIMARY KEY, id TEXT UNIQUE, domain TEXT COLLATE NOCASE, type TEXT,
                           bundleId TEXT, isDonatedBySiri BOOLEAN, direction INTEGER, startDate DATETIME,
                           durationSeconds INTEGER);
'''
START = 1700000000              # 2023-11-14 22:13:20 UTC
START_TEXT = '2023-11-14 22:13:20'
SECOND_SENT, SECOND_RECEIVED, SECOND_NEITHER = 1, 0, 2


def _intents_file(folder, intents):
    """siriremembers.sqlite3 with one Messages intent for each (uuid, start, by_siri)."""
    path = os.path.join(folder, 'siriremembers.sqlite3')
    database = sqlite3.connect(path)
    database.executescript(SCHEMA + "INSERT INTO apps VALUES (1, 'com.example.chat');")
    database.executemany('INSERT INTO intents VALUES (?, ?, ?, 1, 1, 1, 1, 1, ?, ?, 0)', [
        (number, uuid, f'com.example.chat:record-{uuid}', by_siri, start)
        for number, (uuid, start, by_siri) in enumerate(intents, 1)])
    database.commit()
    database.close()
    return path


def _interactions_file(folder, interactions):
    """siriremembers2.sqlite3 for (id, domain, type, app, direction, ((parameter, type, id, fields), ...))."""
    path = os.path.join(folder, 'siriremembers2.sqlite3')
    database = sqlite3.connect(path)
    database.executescript(SECOND_SCHEMA)
    entity = 0
    for number, (identifier, domain, kind, app, direction, entities) in enumerate(interactions, 1):
        database.execute('INSERT INTO interactions VALUES (?, ?, ?, ?, ?, 0, ?, ?, 65)',
                         (number, identifier, domain, kind, app, direction, START - 978307200 + 0.9996))
        for parameter, entity_type, value, fields in entities:
            entity += 1
            database.execute('INSERT INTO entities VALUES (?, ?, ?, ?)', (entity, value, entity_type, fields))
            database.execute('INSERT INTO interactionEntities VALUES (?, ?, ?)', (number, entity, parameter))
    database.commit()
    database.close()
    return path


def _message(identifier, app, direction, *names):
    """A message with a handle, and a name where asked, for both sides and the group."""
    people = [('recipientHandles', 'PersonHandle', 'handle-of-recipient', '{}'),
              ('senderHandle', 'PersonHandle', 'handle-of-sender', '{}')]
    people += [(name, 'Person', f'{name}-id', json.dumps({'name': f'{name} Name'})) for name in names]
    return (identifier, 'Messages', 'INSendMessageIntent', app, direction, people)


class SecondStore(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def _read(self, files, artifact=SiriRemembers.siriRemembersMessages):
        headers, rows, source = artifact.__wrapped__(SimpleNamespace(
            get_files_found=lambda: files, get_relative_path=os.path.basename))
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows], source

    def test_a_record_in_both_files_is_one_row_and_the_others_are_added(self):
        files = [_interactions_file(self.folder, [_message('shared', OTHER, SECOND_SENT),
                                                  _message('second-only', OTHER, SECOND_SENT)]),
                 _intents_file(self.folder, [('shared', START, 0), ('first-only', START + 60, 0)])]
        rows, source = self._read(files)
        self.assertEqual([(row['Intents UUID'], row['Intents ID'], row['Active Row']) for row in rows],
                         [('shared', 1, 'Active'), ('first-only', 2, 'Active'), ('second-only', '', '')])
        self.assertEqual(source, 'siriremembers.sqlite3\nsiriremembers2.sqlite3')

    def test_the_cells_of_an_added_message(self):
        names = ('recipients', 'sender', 'speakableGroupName')
        path = _interactions_file(self.folder, [
            _message(f'{app}-{direction}', app, direction, *names)
            for app in (OTHER, SIGNAL, SNAPCHAT, INSTAGRAM) for direction in (SECOND_SENT, SECOND_RECEIVED)]
            + [_message('no-names', OTHER, SECOND_SENT)])
        rows, _ = self._read([path])
        group = 'speakableGroupName Name'
        self.assertEqual([(row['Direction'], row['Recipient'], row['Sender'], row['Group or Conversation Name'])
                          for row in rows], [
            ('Sent', 'recipients Name', 'sender Name', group), ('Received', 'recipients Name', 'sender Name', group),
            ('Sent', 'handle-of-recipient', 'sender Name', group), ('Received', 'recipients Name', 'handle-of-sender', group),
            ('Sent', group, 'sender Name', group), ('Received', 'recipients Name', 'sender Name', group),
            ('Sent', group, 'sender Name', group), ('Received', 'recipients Name', group, group),
            ('Sent', '', 'Owner', '')])
        for row in rows:
            self.assertEqual((row['Timestamp'], row['Recipient Handle'], row['Sender Handle'], row['Verb'], row['Domain']),
                             (START_TEXT, 'handle-of-recipient', 'handle-of-sender', 'INSendMessageIntent', 'Messages'))

    def test_a_message_with_neither_direction_has_no_direction_or_owner(self):
        rows, _ = self._read([_interactions_file(self.folder, [
            ('unsent', 'Messages', 'INUnsendMessagesIntent', MESSAGES, SECOND_NEITHER, ())])])
        self.assertEqual(len(rows), 1)
        self.assertEqual({rows[0][column] for column in PARTY_COLUMNS + ('Direction', 'Record UUID')}, {''})

    def test_added_calls_and_media(self):
        person = (('contacts', 'Person', 'id', '{"name": "Person"}'), ('contactHandles', 'PersonHandle', 'handle', '{}'))
        path = _interactions_file(self.folder, [
            ('out', 'Calls', 'INStartCallIntent', OTHER, SECOND_SENT, person),
            ('in', 'Calls', 'INStartCallIntent', OTHER, SECOND_RECEIVED, person),
            ('play', 'Media', 'INPlayMediaIntent', OTHER, SECOND_NEITHER, (
                ('items', 'MediaItem', 'one', '{"artist": "Artist", "title": "Title", "mediaType": "song"}'),
                ('items', 'MediaItem', 'two', '{"title": "Only Title"}'))),
            ('add', 'Media', 'INAddMediaIntent', OTHER, SECOND_NEITHER, ())])
        calls, _ = self._read([path], SiriRemembers.siriRemembersCalls)
        self.assertEqual([tuple(row[column] for column in PARTY_COLUMNS + ('Direction', 'Duration')) for row in calls],
                         [('Person', 'handle', 'Owner', 'Owner', 'Outgoing', '00:01:05'),
                          ('Owner', 'Owner', 'Person', 'handle', 'Incoming', '00:01:05')])
        media, _ = self._read([path], SiriRemembers.siriRemembersMedia)
        self.assertEqual([(row['Media'], row['Entity Type'], row['Intents UUID']) for row in media],
                         [('Title Artist', 'MediaItem', 'play'), ('Only Title', 'MediaItem', 'play'), ('', '', 'add')])

    def test_an_added_call_with_an_unknown_direction_has_no_direction(self):
        path = _interactions_file(self.folder, [
            ('call', 'Calls', 'INStartCallIntent', OTHER, SECOND_NEITHER, (('contactHandles', 'PersonHandle', 'handle', '{}'),))])
        rows, _ = self._read([path], SiriRemembers.siriRemembersCalls)
        self.assertEqual(len(rows), 1)
        self.assertEqual([rows[0][column] for column in PARTY_COLUMNS + ('Direction',)], [''] * 5)

    def test_a_value_that_is_not_text_does_not_cost_the_report(self):
        path = _interactions_file(self.folder, [
            ('odd', 'Media', 'INPlayMediaIntent', OTHER, SECOND_NEITHER,
             (('items', 'MediaItem', 'one', '{"title": 7, "artist": "Artist"}'),)),
            ('good', 'Media', 'INPlayMediaIntent', OTHER, SECOND_NEITHER,
             (('items', 'MediaItem', 'two', '{"title": "Title", "artist": null}'),)),
            ('message', 'Messages', 'INSendMessageIntent', OTHER, SECOND_RECEIVED,
             (('sender', 'Person', 'three', '{"name": ["x"]}'),))])
        media, _ = self._read([path], SiriRemembers.siriRemembersMedia)
        self.assertEqual([(row['Intents UUID'], row['Media']) for row in media], [('odd', 'Artist'), ('good', 'Title')])
        messages, _ = self._read([path])
        self.assertEqual([row['Sender'] for row in messages], [''])

    def test_one_unreadable_file_or_entity_does_not_cost_the_other_rows(self):
        broken = ('sender', 'Person', 'id', '{"name": ')
        second = _interactions_file(self.folder, [
            ('second-only', 'Messages', 'INSendMessageIntent', OTHER, SECOND_RECEIVED, (broken,))])
        first = _intents_file(self.folder, [('first-only', START, 0)])
        os.mkdir(os.path.join(self.folder, 'bad'))
        for good, name, identifier in ((second, 'siriremembers.sqlite3', 'second-only'),
                                       (first, 'siriremembers2.sqlite3', 'first-only')):
            bad = os.path.join(self.folder, 'bad', name)
            with open(bad, 'wb') as file:
                file.write(b'not a database')
            with self.subTest(unreadable=name):
                self.assertEqual([row['Intents UUID'] for row in self._read([bad, good])[0]], [identifier])

    def test_rows_that_share_a_second_are_all_reported(self):
        rows, _ = self._read([_intents_file(self.folder, [
            ('a', START, 0), ('b', START, 0), ('c', START, 0),
            ('siri', START + 60, 1), ('its-pair', START + 60, 0)])])
        self.assertEqual([(row['Intents UUID'], row['Active Row'], row['Record UUID']) for row in rows], [
            ('a', 'Active', 'record-a'), ('b', 'Active', 'record-b'), ('c', 'Active', 'record-c'),
            ('siri', 'Active', 'record-its-pair'), ('its-pair', 'Inactive', 'record-its-pair')])


if __name__ == '__main__':
    unittest.main()
