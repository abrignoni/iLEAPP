"""googleVoice on constructed stores: every threadingStore.sqlite is read, and calls show the thread's numbers.

All data here is synthetic. The two stores hold the same thread key, as two accounts on one
device in contact with the same number could.
"""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import googleVoice  # pylint: disable=wrong-import-position

# The columns of the store on the tested images that the module reads.
SCHEMA = '''
CREATE TABLE Participant(phoneNumberE164 TEXT NOT NULL, isBlocked INTEGER NOT NULL);
CREATE TABLE Thread(threadKey TEXT NOT NULL, threadType INTEGER NOT NULL, groupName TEXT);
CREATE TABLE ThreadParticipant(phoneNumberE164 TEXT NOT NULL, threadKey TEXT NOT NULL, threadType INTEGER NOT NULL);
CREATE TABLE ThreadItem(threadItemKey TEXT NOT NULL, threadItemType INTEGER NOT NULL, sortID INTEGER NOT NULL,
    isUnread INTEGER NOT NULL, messageText TEXT, senderPhoneNumber TEXT, isSystemMessage INTEGER NOT NULL,
    isDeleted INTEGER NOT NULL, ringGroupName TEXT, ringGroupPhoneNumber TEXT, transferredFromE164 TEXT,
    transferredToE164 TEXT, duration REAL NOT NULL, timestamp REAL NOT NULL, itemType TEXT NOT NULL,
    threadKey TEXT, threadType INTEGER);
CREATE TABLE MMSAttachmentInfo(attachmentKey TEXT NOT NULL, threadItemKey TEXT NOT NULL, threadItemType INTEGER NOT NULL);
CREATE TABLE Transcript(threadItemKey TEXT NOT NULL, threadItemType INTEGER NOT NULL, text TEXT NOT NULL,
    confidence REAL NOT NULL);
'''
CONTACT = '+13055550100'
SECOND_CONTACT = '+13055550101'
ONE, TWO = '100000000000000000001', '100000000000000000002'


def _store(root, folder, own_number):
    """A store with one group call thread and one thread holding a message, a call and a voicemail."""
    path = root / f'mobile/Containers/Shared/AppGroup/UUID/Library/Application Support/{folder}/threadingStore.sqlite'
    path.parent.mkdir(parents=True)
    with sqlite3.connect(path) as conn:
        conn.executescript(SCHEMA)
        conn.executemany('INSERT INTO Participant VALUES (?, 0)', [(CONTACT,), (SECOND_CONTACT,)])
        conn.executemany('INSERT INTO Thread VALUES (?, 1, ?)', [('t.one', None), ('g.two', 'Synthetic Group')])
        conn.executemany('INSERT INTO ThreadParticipant VALUES (?, ?, 1)',
                         [(CONTACT, 't.one'), (SECOND_CONTACT, 'g.two'), (CONTACT, 'g.two')])
        for sort_id, (item_type, sender, thread) in enumerate((
                ('SmsOut', own_number, 't.one'), ('OutgoingCall', own_number, 't.one'),
                ('MissedCall', CONTACT, 't.one'), ('OutgoingCall', own_number, 'g.two'),
                ('Voicemail', CONTACT, 't.one'))):
            conn.execute('INSERT INTO ThreadItem (threadItemKey, threadItemType, sortID, isUnread, messageText, '
                         'senderPhoneNumber, isSystemMessage, isDeleted, duration, timestamp, itemType, threadKey, '
                         'threadType) VALUES (?, 1, ?, 0, ?, ?, 0, 0, 5.0, ?, ?, ?, 1)',
                         (f'item{sort_id}', sort_id, 'synthetic', sender, 1700000000.5 + sort_id, item_type, thread))
    conn.close()
    return path


class GoogleVoiceStoresTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.first = _store(root, ONE, '+13055550198')
        self.second = _store(root, TWO, '+13055550199')

    def _run(self, name, files=None):
        """Rows as dictionaries, and the source path returned."""
        files = files or [self.first, f'{self.first}-wal', self.second]
        context = SimpleNamespace(get_files_found=lambda: [str(f) for f in files])
        headers, rows, source = getattr(googleVoice, name).__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows], source

    def test_every_store_is_read_and_named(self):
        for name, per_store in (('googleVoiceMessages', 1), ('googleVoiceCalls', 3),
                                ('googleVoiceVoicemails', 1), ('googleVoiceContacts', 2)):
            with self.subTest(artifact=name):
                rows, source = self._run(name)
                self.assertEqual([r['Account Folder'] for r in rows], [ONE] * per_store + [TWO] * per_store)
                self.assertEqual(source, f'{self.first}\n{self.second}')

    def test_one_store_is_returned_as_the_source(self):
        self.assertEqual(self._run('googleVoiceCalls', [self.second])[1], str(self.second))

    def test_a_thread_key_two_stores_hold_is_two_conversations(self):
        rows, _ = self._run('googleVoiceMessages')
        self.assertEqual([r['Thread Key'] for r in rows], ['t.one', 't.one'])
        view = googleVoice.__artifacts_v2__['googleVoiceMessages']['data_views']['conversation']
        self.assertEqual([r[view['conversationDiscriminatorColumn']] for r in rows], [f'{ONE}/t.one', f'{TWO}/t.one'])

    def test_calls_show_the_numbers_of_their_thread(self):
        rows, _ = self._run('googleVoiceCalls', [self.first])
        self.assertEqual([(r['Direction'], r['Thread Participants'], r['senderPhoneNumber (as stored)']) for r in rows], [
            ('Outgoing', CONTACT, '+13055550198'),
            ('Missed', CONTACT, CONTACT),
            ('Outgoing', f'{CONTACT}, {SECOND_CONTACT}', '+13055550198')])


if __name__ == '__main__':
    unittest.main()
