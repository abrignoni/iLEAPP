"""Google Chat reactions: every emoji and every user stored beside it is read.

The reader used to take one emoji and one user, so a message with two emoji showed none. The
values here are constructed and carry no evidence content.
"""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import googleChat  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

SENT = 1_700_000_000_000_000


def _varint(value):
    out = bytearray()
    while value > 0x7f:
        out.append(value & 0x7f | 0x80)
        value >>= 7
    return bytes(out) + bytes([value])


def _field(number, value):
    if isinstance(value, int):
        return _varint(number << 3) + _varint(value)
    return _varint(number << 3 | 2) + _varint(len(value)) + value


def _entry(emoji, *numbers, users=()):
    """One entry of the reactions column; numbers are fields 2, 3 and 4."""
    reaction = _field(1, emoji) + b''.join(
        _field(number, value) for number, value in enumerate(numbers, 2) if value is not None)
    return _field(1, _field(1, reaction)
                  + b''.join(_field(2, _field(1, user)) for user in users))


def _emoji(text):
    return _field(1, text.encode())


class GoogleChatReactionsTests(unittest.TestCase):

    def _read(self, blob):
        return googleChat._reactions(blob)  # pylint: disable=protected-access

    def test_several_emoji_and_users(self):
        blob = (_entry(_emoji('\U0001f44d'), 2, 1, SENT, users=(b'11', b'22'))
                + _entry(_emoji('1\ufe0f\u20e3'), 1, 0, SENT + 1))
        self.assertEqual(self._read(blob), [
            ('\U0001f44d', 2, 1, SENT, ['11', '22']), ('1\ufe0f\u20e3', 1, 0, SENT + 1, [])])

    def test_custom_emoji_and_fields_not_stored(self):
        self.assertEqual(self._read(_entry(_field(2, _field(3, b':wave:')))),
                         [(':wave:', None, None, None, [])])

    def test_no_reactions(self):
        for blob in (None, b'', b'\xfe\xff\x00'):
            self.assertEqual(self._read(blob), [])

    def test_rows(self):
        """ One row per emoji, a message without its group or author kept, a bad value skipped. """
        with tempfile.TemporaryDirectory() as folder:
            store = pathlib.Path(folder) / 'user_accounts' / 'owner' / 'dynamite.db'
            store.parent.mkdir(parents=True)
            db = sqlite3.connect(store)
            db.executescript('''
                CREATE TABLE topic_messages (reactions, create_time, creator_id, text_body,
                                             group_id, topic_id, id);
                CREATE TABLE Groups (group_id, name);
                CREATE TABLE users (user_id, name);
                INSERT INTO users VALUES ('11', 'User A');''')
            good = (_entry(_emoji('a'), 1, 1, SENT + 5_000_000, users=(b'11',))
                    + _entry(_emoji('b'), 3, None, SENT + 9_000_000, users=(b'99',)))
            for blob, name in ((good, 'm1'), (b'\x0a\xff', 'bad'), (b'\x15', 'cut short'),
                                (b'\xfe\xff\x00', 'none')):
                db.execute('INSERT INTO topic_messages VALUES (?,?,?,?,?,?,?)',
                           (blob, SENT, '11', 'text', 'g', 't', name))
            db.execute('INSERT INTO topic_messages VALUES (?,?,?,?,?,?,?)',
                       (_entry(_emoji('c'), 1, 0, SENT), SENT + 1, 'gone', 'text', 'g', 't', 'm2'))
            db.commit()
            db.close()

            class _Context(Context):
                """ A context holding only the constructed store. """
                @staticmethod
                def get_files_found():
                    return [str(store)]

                @staticmethod
                def get_relative_path(full_path):
                    return pathlib.Path(full_path).name

            headers, rows, source = getattr(googleChat.google_chat_reactions, '__wrapped__')(_Context)
        self.assertEqual(source, str(store))
        self.assertEqual([len(row) for row in rows], [len(headers)] * 3)
        sent = datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc)
        self.assertEqual(rows[0], (sent.replace(second=25), sent, 'a', 'User A', '11', 'Yes', 1,
                                   'User A', 'text', None, 'g', 'm1', 'owner'))
        self.assertEqual(rows[1], (sent.replace(second=29), sent, 'b', '', '99', '', 3,
                                   'User A', 'text', None, 'g', 'm1', 'owner'))
        self.assertEqual((rows[2][2], rows[2][7], rows[2][11]), ('c', None, 'm2'))

if __name__ == '__main__':
    unittest.main()
