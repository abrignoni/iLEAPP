"""Signal - Messages names the group a message belongs to and labels its conversation with it.

The databases here are synthetic: only the columns the module reads, with made-up identifiers.
"""
import pathlib
import plistlib
import sqlite3
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import signalIOS  # pylint: disable=wrong-import-position

INTERACTIONS = ('CREATE TABLE model_TSInteraction (id INTEGER PRIMARY KEY, uniqueId TEXT, timestamp INTEGER, '
                'receivedAtTimestamp INTEGER, recordType INTEGER, body TEXT, authorPhoneNumber TEXT, '
                'authorUUID TEXT, uniqueThreadId TEXT);')
THREADS = 'CREATE TABLE model_TSThread (uniqueId TEXT, contactPhoneNumber TEXT, contactUUID TEXT'


def _group_model(**fields):
    """A keyed archive of one object holding the given fields, as groupModel stores it."""
    keys = {'$class': plistlib.UID(len(fields) + 2)}
    keys.update({name: plistlib.UID(number + 2) for number, name in enumerate(fields)})
    return plistlib.dumps({
        '$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': plistlib.UID(1)},
        '$objects': ['$null', keys, *fields.values(),
                     {'$classname': 'SyntheticGroupModel', '$classes': ['SyntheticGroupModel', 'NSObject']}],
    }, fmt=plistlib.PlistFormat.FMT_BINARY)


def _messages(connection, *thread_ids):
    """The artifact's rows, as dicts, for one incoming message in each given thread."""
    connection.executescript(INTERACTIONS)
    connection.executemany(
        'INSERT INTO model_TSInteraction (uniqueId, timestamp, receivedAtTimestamp, recordType, body, '
        'authorUUID, uniqueThreadId) VALUES (?, ?, ?, 19, ?, ?, ?)',
        [(f'm{n}', 1700000000000 + n, 1700000000000 + n, f'text {n}', 'uuid-sender', thread_id)
         for n, thread_id in enumerate(thread_ids)])
    with patch.object(signalIOS, '_open_signal_database', lambda context: iter([(connection, 'signal.sqlite')])):
        headers, rows, _ = signalIOS.get_signalIOSMessages.__wrapped__(SimpleNamespace())
    names = [header if isinstance(header, str) else header[0] for header in headers]
    return [dict(zip(names, row, strict=True)) for row in rows]


class SignalMessageGroupName(unittest.TestCase):

    def _rows(self, threads, *thread_ids):
        connection = sqlite3.connect(':memory:')
        connection.execute(THREADS + ', groupModel BLOB)')
        connection.executemany('INSERT INTO model_TSThread VALUES (?, ?, ?, ?)', threads)
        return _messages(connection, *thread_ids)

    def test_a_group_message_names_its_group_and_a_direct_one_keeps_its_contact(self):
        rows = self._rows([('a', None, None, _group_model(revision=3, groupName='Synthetic group')),
                           ('b', '+15555550100', 'uuid-b', None), ('c', None, 'uuid-c', None),
                           ('d', None, None, _group_model(revision=3))], 'a', 'b', 'a', 'c', 'd', 'gone')
        self.assertEqual([(row['Thread ID'], row['Group Name'], row['Conversation With']) for row in rows],
                         [('a', 'Synthetic group', 'Synthetic group'), ('b', '', '+15555550100'),
                          ('a', 'Synthetic group', 'Synthetic group'), ('c', '', 'uuid-c'),
                          ('d', '', ''), ('gone', '', '')])
        self.assertEqual([(row['Message'], row['Attachment Count'], row['Read'], row['Author']) for row in rows[:1]],
                         [('text 0', 0, '', 'uuid-sender')])

    def test_a_group_model_that_does_not_decode_is_logged_once_and_keeps_every_message(self):
        model = _group_model(groupName='Synthetic group')
        with patch.object(signalIOS, 'logfunc') as log:
            rows = self._rows([('a', None, None, model[:-20]), ('b', None, None, model)], 'a', 'a', 'b')
        self.assertEqual([row['Group Name'] for row in rows], ['', '', 'Synthetic group'])
        self.assertEqual(log.call_count, 1)

    def test_a_database_without_the_group_model_column_keeps_its_messages(self):
        connection = sqlite3.connect(':memory:')
        connection.execute(THREADS + ')')
        connection.execute("INSERT INTO model_TSThread VALUES ('a', '+15555550100', NULL)")
        self.assertEqual([(row['Group Name'], row['Conversation With']) for row in _messages(connection, 'a', 'b')],
                         [('', '+15555550100'), ('', '')])

    def test_the_conversation_view_uses_columns_the_artifact_has(self):
        connection = sqlite3.connect(':memory:')
        connection.execute(THREADS + ', groupModel BLOB)')
        row, = _messages(connection, 'a')
        view = signalIOS.__artifacts_v2__['get_signalIOSMessages']['data_views']['conversation']
        self.assertEqual([value for key, value in view.items() if key.endswith('Column') and value not in row], [])
        self.assertEqual(view['conversationLabelColumn'], 'Conversation With')


if __name__ == '__main__':
    unittest.main()
