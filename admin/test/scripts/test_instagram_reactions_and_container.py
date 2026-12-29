"""Instagram Threads reads both reaction key layouts, the audio-only flag and the app container."""
import datetime
import inspect
import plistlib
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

from scripts.artifacts import instagramThreads as module

STORE = 'Library/Application Support/DirectSQLiteDatabase/1.db'
METADATA = '.com.apple.mobile_container_manager.metadata.plist'
WHEN = datetime.datetime(2023, 1, 2, 3, 4, 5)
OLD = {'emojiUnicode': 'A', 'serverTimestamp': WHEN, 'userId': '7'}
NEW = {'USER_BASED_REACTION_EMOJI_UNICODE': 'A', 'USER_BASED_REACTION_SERVER_TIMESTAMP': WHEN,
       'USER_BASED_REACTION_USER_ID': '7'}


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def named(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


def message(reactions=(), activity=None):
    return {'IGDirectPublishedMessageMetadata*metadata': {
                'NSString*senderPk': '7', 'NSString*threadId': 't', 'NSDate*serverTimestamp': WHEN},
            'IGDirectPublishedMessageContent*content': {
                'IGDirectThreadActivityAnnouncement*threadActivity': activity},
            'NSArray<IGDirectMessageReaction *>*reactions': list(reactions)}


class InstagramReactionsAndContainer(unittest.TestCase):
    def run_module(self, function, messages, containers=('ONE',), bundles=None):
        """Archives are keyed by number so no keyed archive has to be written for the test."""
        archives = {str(i).encode(): value for i, value in enumerate(messages)}
        with tempfile.TemporaryDirectory() as root:
            for folder in containers:
                container = Path(root) / 'mobile/Containers/Data/Application' / folder
                store = container / STORE
                store.parent.mkdir(parents=True)
                with closing(sqlite3.connect(store)) as db:
                    db.execute('CREATE TABLE threads (thread_id, viewer_id, metadata)')
                    db.execute("INSERT INTO threads VALUES ('t', '7', X'')")
                    db.execute('CREATE TABLE messages (message_id, thread_id, archive)')
                    db.executemany("INSERT INTO messages VALUES (1, 't', ?)", [(key,) for key in archives])
                    db.commit()
                if folder in (bundles or {}):
                    (container / METADATA).write_bytes(
                        plistlib.dumps({'MCMMetadataIdentifier': bundles[folder]}))
            with mock.patch.object(module, 'get_plist_content', side_effect=archives.get):
                return named(inspect.unwrap(function)(Context(root)))

    def test_both_reaction_layouts(self):
        rows = self.run_module(module.instagram_threads, [message([OLD]), message([NEW]), message()])
        when = WHEN.replace(tzinfo=datetime.timezone.utc)
        self.assertEqual([(r['DM Reaction'], r['DM Reaction Server Timestamp'], r['Reaction User ID'])
                          for r in rows], [('A', when, '7'), ('A', when, '7'), ('', '', '')])

    def test_audio_only_flag(self):
        rows = self.run_module(module.instagram_calls, [
            message(activity={'NSString*voipTitle': 'x', 'BOOLthreadHasAudioOnlyCall': True}),
            message(activity={'NSString*voipTitle': 'x', 'BOOLthreadHasAudioOnlyCall': False}),
            message(activity={'NSString*voipTitle': 'x'}),
            message(activity={'NSString*voipTitle': None})])
        self.assertEqual([row['Audio Only Flag'] for row in rows], ['True', 'False', ''])

    def test_rows_of_both_containers_are_kept_and_named(self):
        for function in (module.instagram_threads, module.instagram_calls):
            rows = self.run_module(function, [message(activity={'NSString*voipTitle': 'x'})],
                                   ('ONE', 'TWO'), {'ONE': 'com.example.one'})
            self.assertEqual([row['App Container'] for row in rows], ['com.example.one', 'TWO'])

    def test_conversation_key_separates_copies_in_two_app_containers(self):
        """Same thread and account in two containers must not merge into one conversation."""
        rows = self.run_module(module.instagram_threads, [message()],
                               ('ONE', 'TWO'), {'ONE': 'com.example.one'})
        self.assertEqual([row['Account ID'] for row in rows], ['7', '7'])
        self.assertEqual([row['Thread ID'] for row in rows], ['t', 't'])
        keys = [row['Conversation Key'] for row in rows]
        self.assertEqual(keys, ['com.example.one/7/t', 'TWO/7/t'])
        self.assertEqual(len(set(keys)), 2)
        self.assertEqual(
            module.__artifacts_v2__['instagram_threads']['data_views']['conversation']
            ['conversationDiscriminatorColumn'], 'Conversation Key')

    def test_calls_carry_the_account_id(self):
        rows = self.run_module(module.instagram_calls,
                               [message(activity={'NSString*voipTitle': 'x'})], ('ONE',))
        self.assertEqual([row['Account ID'] for row in rows], ['7'])


if __name__ == '__main__':
    unittest.main()
