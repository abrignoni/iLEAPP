"""Binary cookies: the stored flag field is shown beside the two named bits.

The file is constructed here and carries no evidence content.
"""
import pathlib
import struct
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import appCookies  # pylint: disable=wrong-import-position


def _cookie(flags):
    texts = [b'.example.com\0', b'name\0', b'/\0', b'value\0']
    offsets, end = [], 56
    for text in texts:
        offsets.append(end)
        end += len(text)
    return struct.pack('<4i4i8x2d', end, 0, flags, 0, *offsets, 700_000_000.0, 600_000_000.0) + b''.join(texts)


def _file(*flags):
    records = [_cookie(value) for value in flags]
    start = 8 + 4 * len(records) + 4
    offsets = [start + sum(map(len, records[:index])) for index in range(len(records))]
    page = (b'\x00\x00\x01\x00' + struct.pack(f'<{len(records) + 1}i', len(records), *offsets)
            + b'\0' * 4 + b''.join(records))
    return b'cook' + struct.pack('>2i', 1, len(page)) + page


class _Context:
    def __init__(self, path):
        self.path = path

    def get_files_found(self):
        return [str(self.path)]

    def get_relative_path(self, path):
        return pathlib.Path(path).name


class AppCookiesTests(unittest.TestCase):

    def test_stored_flags_tell_a_blank_cell_from_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'Cookies.binarycookies'
            path.write_bytes(_file(0, 5, 32, 37))
            headers, rows, _source = appCookies.appCookies.__wrapped__(_Context(path))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        rows = [dict(zip(names, row)) for row in rows]
        self.assertIn(('Flags (as stored)', 'number'), headers)
        self.assertEqual([(row['Flags'], row['Flags (as stored)']) for row in rows], [
            ('', 0), ('Secure, HTTP Only', 5), ('', 32), ('Secure, HTTP Only', 37)])
        self.assertEqual({row['Domain'] for row in rows}, {'.example.com'})


if __name__ == '__main__':
    unittest.main()
