"""Venmo - Users on constructed feed files: one row per user id and username."""
import plistlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import venmo


def user(user_id, username):
    return {'id': user_id, 'username': username, 'display_name': f'Name of {username}',
            'date_joined': '2021-06-01T00:00:00'}


def run(feeds):
    """Write (file name, [(actor, target)]) feeds and read them in the order given."""
    with tempfile.TemporaryDirectory() as temp:
        paths = []
        for name, pairs in feeds:
            path = Path(temp) / name
            stories = [{'type': 'payment', 'payment': {'actor': actor, 'target': {'user': target}}}
                       for actor, target in pairs]
            path.write_bytes(plistlib.dumps({'stories': stories}))
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: Path(p).name)
        headers, rows, _ = venmo.venmo_users.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class TestVenmoUsersKey(unittest.TestCase):
    def test_same_id_with_different_usernames_gives_two_rows(self):
        rows = run([('PublicFeed', [(user('1', 'user-a'), user('1', 'user-b'))])])
        self.assertEqual([(r['User ID'], r['Display Name'], r.get('Username')) for r in rows],
                         [('1', 'Name of user-a', 'user-a'), ('1', 'Name of user-b', 'user-b')])

    def test_different_ids_with_the_same_username_give_two_rows(self):
        rows = run([('PublicFeed', [(user('1', 'user-a'), user('2', 'user-a'))])])
        self.assertEqual([(r['User ID'], r['Username']) for r in rows],
                         [('1', 'user-a'), ('2', 'user-a')])

    def test_same_user_in_two_feeds_gives_one_row_naming_the_first_file_read(self):
        pair = [(user('1', 'user-a'), user('2', 'user-b'))]
        # Both orders, so the first file read is not confused with the first by name.
        for order in (('PublicFeed', 'FriendsFeed'), ('FriendsFeed', 'PublicFeed')):
            with self.subTest(order):
                rows = run([(name, pair) for name in order])
                self.assertEqual([(r['User ID'], r['First Source File']) for r in rows],
                                 [('1', order[0]), ('2', order[0])])


if __name__ == '__main__':
    unittest.main()
