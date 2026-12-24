"""Signal - Conversations reads a thread's state from the table Signal keeps it in, and
Signal - Contacts leaves the unregistered placeholder out of the time column.

The databases here are synthetic and unencrypted: only the columns the module reads,
with made-up identifiers.
"""
import pathlib
import sqlite3
import sys
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import signalIOS  # pylint: disable=wrong-import-position

MUTED = 1700000000000
MUTED_TIME = datetime.fromtimestamp(MUTED / 1000, timezone.utc)

THREADS = '''
CREATE TABLE model_TSInteraction (id INTEGER PRIMARY KEY, uniqueThreadId TEXT);
CREATE TABLE model_TSThread (id INTEGER PRIMARY KEY, uniqueId TEXT, creationDate INTEGER,
    contactPhoneNumber TEXT, contactUUID TEXT, groupModel BLOB, isArchived INTEGER,
    isMarkedUnread INTEGER, messageDraft TEXT, mutedUntilTimestamp INTEGER);
INSERT INTO model_TSInteraction (uniqueThreadId) VALUES ('thread-a'), ('thread-a');
'''
ASSOCIATED = '''
CREATE TABLE thread_associated_data (id INTEGER PRIMARY KEY, threadUniqueId TEXT,
    isArchived INTEGER, isMarkedUnread INTEGER, mutedUntilTimestamp INTEGER);
'''


def _run(artifact, connection):
    """The artifact's rows, as dicts, for one opened database."""
    with patch.object(signalIOS, '_open_signal_database',
                      lambda context: iter([(connection, 'signal.sqlite')])):
        headers, rows, _ = artifact.__wrapped__(SimpleNamespace())
    names = [header if isinstance(header, str) else header[0] for header in headers]
    return [dict(zip(names, row)) for row in rows]


class SignalThreadState(unittest.TestCase):

    def _threads(self, *scripts):
        connection = sqlite3.connect(':memory:')
        for script in (THREADS,) + scripts:
            connection.executescript(script)
        return _run(signalIOS.get_signalIOSThreads, connection)

    def test_the_associated_table_wins_over_the_obsolete_columns(self):
        first, second = self._threads(ASSOCIATED, f'''
            INSERT INTO model_TSThread VALUES
                (1, 'thread-a', 1600000000000, '+15555550100', NULL, NULL, 0, 0, 'draft', 0),
                (2, 'thread-b', 1600000001000, NULL, 'uuid-b', NULL, 1, 1, NULL, {MUTED});
            INSERT INTO thread_associated_data VALUES (1, 'thread-b', 0, 0, 0),
                                                      (2, 'thread-a', 1, 1, {MUTED});''')
        self.assertEqual((first['Archived'], first['Marked Unread'], first['Muted Until']),
                         ('Yes', 'Yes', MUTED_TIME))
        self.assertEqual((second['Archived'], second['Marked Unread'], second['Muted Until']),
                         ('No', 'No', ''))
        self.assertEqual((first['Thread ID'], first['Draft Message'], first['Message Count'],
                          first['Conversation With']), ('thread-a', 'draft', 2, '+15555550100'))

    def test_a_thread_without_an_associated_row_is_blank_not_the_obsolete_value(self):
        row, = self._threads(ASSOCIATED, f'''
            INSERT INTO model_TSThread VALUES
                (1, 'thread-a', 1600000000000, NULL, 'uuid-a', NULL, 1, 1, NULL, {MUTED});''')
        self.assertEqual((row['Archived'], row['Marked Unread'], row['Muted Until']), ('', '', ''))

    def test_an_older_database_keeps_using_the_thread_columns(self):
        row, = self._threads(f'''
            INSERT INTO model_TSThread VALUES
                (1, 'thread-a', 1600000000000, NULL, 'uuid-a', NULL, 1, 0, NULL, {MUTED});''')
        self.assertEqual((row['Archived'], row['Marked Unread'], row['Muted Until']),
                         ('Yes', 'No', MUTED_TIME))

    def test_the_unregistered_placeholder_is_not_a_time(self):
        connection = sqlite3.connect(':memory:')
        connection.executescript(f'''
            CREATE TABLE model_SignalRecipient (id INTEGER PRIMARY KEY, recipientPhoneNumber TEXT,
                recipientUUID TEXT, unregisteredAtTimestamp INTEGER, uniqueId TEXT);
            INSERT INTO model_SignalRecipient VALUES (1, '+15555550101', NULL, 1, 'a'),
                (2, '+15555550102', NULL, {MUTED}, 'b'), (3, '+15555550103', NULL, NULL, 'c');''')
        rows = _run(signalIOS.get_signalIOSContacts, connection)
        self.assertEqual([(row['Unregistered'], row['Unregistered Timestamp']) for row in rows],
                         [('Yes', ''), ('Yes', MUTED_TIME), ('No', '')])


if __name__ == '__main__':
    unittest.main()
