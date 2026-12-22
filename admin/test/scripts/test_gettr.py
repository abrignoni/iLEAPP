"""GETTR: reactions, session tokens kept out of App State, and columns shown as stored.

Every value here is constructed and carries no evidence content.
"""
import base64
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import gettr  # pylint: disable=wrong-import-position

ISSUED = 1_700_000_000
EXPIRES = 1_800_000_000
MARKER = '[reported in GETTR - Session Tokens]'


def _utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc)


def _jwt(claims):
    body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip('=')
    return f'synthetic-header.{body}.synthetic-signature'


class _Context:
    def __init__(self, *files):
        self.files = [str(path) for path in files]

    def get_files_found(self):
        return self.files


class GettrTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)

    def _store(self, name, script, *inserts):
        path = self.folder / name
        with closing(sqlite3.connect(path)) as db:
            db.executescript(script)
            for statement, rows in inserts:
                db.executemany(statement, rows)
            db.commit()
        return path

    def _kv(self, name, *rows):
        return self._store(name, 'CREATE TABLE kv (_id INTEGER PRIMARY KEY, key TEXT, value TEXT)',
                           ('INSERT INTO kv (key, value) VALUES (?, ?)', rows))

    @staticmethod
    def _run(name, *files):
        headers, rows, source = getattr(gettr, name).__wrapped__(_Context(*files))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows], headers, source

    def _tokens_and_state(self, value):
        path = self._kv('g.db', ('user_me', value), ('lang', 'xx'))
        tokens, _headers, source = self._run('gettr_ios_session_tokens', path)
        state, _headers, _source = self._run('gettr_ios_app_state', path)
        self.assertEqual(state[0]['Value (as stored)'], 'xx')
        return tokens, state[1]['Value (as stored)'], source

    def test_tokens_move_to_their_own_artifact(self):
        token, refresh = _jwt({'iat': ISSUED, 'exp': EXPIRES}), 'not a web token'
        record = {'refreshToken': refresh, 'token': token, 'biometricsEnabled': False,
                  'userInfo': {'userId': 'synthetic-é'}}
        tokens, shown, source = self._tokens_and_state(json.dumps(record))
        self.assertEqual([list(row.values()) for row in tokens], [
            [_utc(ISSUED), _utc(EXPIRES), 'synthetic-é', 'token', token],
            ['', '', 'synthetic-é', 'refreshToken', refresh]])
        self.assertEqual(json.loads(shown), {**record, 'token': MARKER, 'refreshToken': MARKER})
        self.assertIn('synthetic-é', shown)
        self.assertTrue(source.endswith('g.db'))

    def test_one_token_only(self):
        tokens, shown, _source = self._tokens_and_state('{"token":"abc","refreshToken":null}')
        self.assertEqual([row['Token'] for row in tokens], ['abc'])
        self.assertEqual(shown, f'{{"token":"{MARKER}","refreshToken":null}}')

    def test_other_values_are_left_as_stored(self):
        for number, value in enumerate(('plain text', '["token"]', '{ "userInfo": {} }')):
            with self.subTest(value=value):
                self.folder = self.folder / str(number)
                self.folder.mkdir()
                self.assertEqual(self._tokens_and_state(value), ([], value, ''))

    def _chat(self):
        return self._store('db_usynthetic.sqlite', '''
            CREATE TABLE messages (id TEXT, channel_cid TEXT);
            CREATE TABLE users (id TEXT, created_at INTEGER, last_active INTEGER, online INTEGER,
                                banned INTEGER, extra_data TEXT);
            CREATE TABLE members (user_id TEXT, channel_cid TEXT, role TEXT, channel_role TEXT,
                                  invited INTEGER, banned INTEGER, shadow_banned INTEGER);
            CREATE TABLE reads (last_read INTEGER, user_id TEXT, channel_cid TEXT,
                                unread_messages INTEGER);
            CREATE TABLE reactions (user_id TEXT, message_id TEXT, type TEXT, created_at INTEGER,
                                    score INTEGER, extra_data TEXT);''',
                           ('INSERT INTO messages VALUES (?, ?)', [('m1', 'channel-1')]),
                           ('INSERT INTO users VALUES (?, ?, NULL, 0, 0, ?)',
                            [('u1', ISSUED, '{"username": "one"}')]),
                           ('INSERT INTO members VALUES (?, ?, NULL, NULL, 0, 0, 0)',
                            [('u1', 'channel-1')]),
                           ('INSERT INTO reactions VALUES (?, ?, ?, ?, ?, NULL)',
                            [('u2', 'gone', 'like', ISSUED + 1, 0), ('u1', 'm1', '7', ISSUED, 1)]))

    def test_reactions(self):
        rows, headers, _source = self._run('gettr_ios_reactions', self._chat())
        self.assertEqual(headers[0], ('Reaction Timestamp', 'datetime'))
        self.assertEqual([tuple(row.values()) for row in rows], [
            (_utc(ISSUED), 'one', '7', '1', 'channel-1', 'm1', 'u1'),
            (_utc(ISSUED + 1), '', 'like', '0', '', 'gone', 'u2')])

    def test_chat_user_created(self):
        rows, _headers, _source = self._run('gettr_ios_conversation_members', self._chat())
        self.assertEqual([row['Chat User Created'] for row in rows], [_utc(ISSUED)])

    def test_notification_date_is_shown_as_stored(self):
        columns = ('(msg_id TEXT, msg_date INTEGER, msg_action TEXT, msg_user_id TEXT, '
                   'msg_tag TEXT, msg_is_read INTEGER, msg_data TEXT)')
        path = self._store('private_synthetic.db', f'CREATE TABLE mentions {columns}', (
            'INSERT INTO mentions VALUES (?, ?, ?, ?, ?, ?, ?)',
            [('1', 1_700_000_000_000, 'a', 'u', 't', 0, '{"names": ["n"]}')]))
        rows, _headers, _source = self._run('gettr_ios_notifications', path)
        self.assertEqual([tuple(row.values()) for row in rows], [
            ('1700000000000', 'synthetic', 'a', '0', 't', 'u', '1', '{"names": ["n"]}',
             'mentions')])

    def test_cached_images_of_another_app_are_not_reported(self):
        files = []
        for guid in ('GETTR', 'OTHER'):
            root = self.folder / 'mobile/Containers/Data/Application' / guid
            (root / 'Library/Application Support').mkdir(parents=True)
            files.append(self._store(
                f'{root}/Library/Application Support/libCachedImageData.db',
                'CREATE TABLE cacheObject (_id INTEGER, url TEXT, key TEXT, relativePath TEXT, '
                'eTag TEXT, validTill INTEGER, touched INTEGER, length INTEGER)',
                ('INSERT INTO cacheObject (url, key, touched) VALUES (?, ?, ?)',
                 [(guid, guid, ISSUED * 1000)])))
        files.append(self.folder / 'mobile/Containers/Data/Application/GETTR/Library/Preferences'
                     / 'com.gettr.gettr.plist')
        rows, _headers, source = self._run('gettr_ios_cached_images', *files)
        self.assertEqual([(row['URL'], row['Touched Timestamp']) for row in rows],
                         [('GETTR', _utc(ISSUED))])
        self.assertEqual(source, str(files[0]))


if __name__ == '__main__':
    unittest.main()
