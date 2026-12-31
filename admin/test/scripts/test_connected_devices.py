"""conDev: User Name File Offset is where each user name starts in iTunesPrefs. Synthetic files only."""
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import connectedDevices


def prefs(names, prefix=20):
    """The marker, zeros up to 92 bytes from its start, then each name in a 64-byte field."""
    head = b'frpd'.ljust(prefix, b'\0') + connectedDevices.MAGIC_BYTES
    head = head.ljust(prefix + connectedDevices.MAGIC_OFFSET, b'\0')
    return head + b''.join(name.encode().ljust(64, b'\0') for name in names)


def run(*contents):
    with tempfile.TemporaryDirectory() as temp:
        files = []
        for number, content in enumerate(contents):
            path = Path(temp) / str(number) / 'iTunesPrefs'
            path.parent.mkdir()
            path.write_bytes(content)
            files.append(str(path))
        headers, rows, _ = connectedDevices.conDev.__wrapped__(SimpleNamespace(get_files_found=lambda: files))
    assert headers == ('User Name', 'Computer Name', 'User Name File Offset', 'Source File'), headers
    return rows


class TestConnectedDevices(unittest.TestCase):
    def test_every_offset_points_at_its_user_name(self):
        data = prefs(['user one', 'HOST-ONE', 'usér two', 'HOST-TWO', 'user three', 'HOST-THREE'])
        rows = run(data)
        self.assertEqual([r[:2] for r in rows], [('user one', 'HOST-ONE'), ('usér two', 'HOST-TWO'),
                                                ('user three', 'HOST-THREE')])
        for user_name, _, offset, _ in rows:
            name = user_name.encode()
            self.assertEqual(data[int(offset):int(offset) + len(name) + 1], name + b'\0')

    def test_a_last_name_without_a_pair_and_a_file_without_the_marker(self):
        data = prefs(['user one', 'HOST-ONE', 'user two'])
        rows = run(b'frpd'.ljust(400, b'\0'), data)
        self.assertEqual([r[:2] for r in rows], [('user one', 'HOST-ONE'), ('user two', '')])
        self.assertEqual(int(rows[1][2]), data.index(b'user two'))


if __name__ == '__main__':
    unittest.main()
