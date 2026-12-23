"""A Skout picture is read from every form its image cache writes, and a copy the app processed
is used only when no download of the picture is cached. All data is synthetic."""
# pylint: disable=protected-access
import os
import plistlib
import tempfile
import unittest
from unittest import mock

from scripts.artifacts import skout

URL = 'https://img.example.test/p/synthetic_picture_id'
DOWNLOAD = b'\xff\xd8\xff' + b'd' * 10
SMALL = b'\xff\xd8\xff' + b's' * 5
PROCESSED = b'\x89PNG' + b'p' * 50


def _archive(data, mutable):
    """One cache entry: an archived NSData, or an NSMutableData with its bytes under NS.data."""
    root = {'$class': plistlib.UID(2), 'NS.data': data} if mutable else data
    return plistlib.dumps({'$archiver': 'NSKeyedArchiver', '$version': 100000,
                           '$top': {'root': plistlib.UID(1)},
                           '$objects': ['$null', root, {'$classname': 'NSMutableData'}]},
                          fmt=plistlib.FMT_BINARY)  # pylint: disable=no-member


class CachedPictureTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = temp.name

    def entry(self, suffix, data, mutable=False):
        path = os.path.join(self.folder, f'{len(os.listdir(self.folder))}')
        with open(path, 'wb') as handle:
            handle.write(_archive(data, mutable))
        return ('c', f'https://cdn.example.test/synthetic_picture_id{suffix}', path)

    def picked(self, *entries):
        with mock.patch.object(skout, 'check_in_embedded_media', side_effect=lambda path, data, name: data):
            return skout._cached_picture(entries, 'c', URL)

    def test_picture_inside_mutable_data_is_read(self):
        self.assertEqual(self.picked(self.entry('_tn65.jpg-_circular_', PROCESSED, True)), PROCESSED)

    def test_a_download_is_used_before_a_processed_copy_with_more_bytes(self):
        for ending in ('-_circular_', '-<circular>'):
            entries = [self.entry('_tn65.jpg' + ending, PROCESSED, True), self.entry('_tn65.jpg', SMALL),
                       self.entry('_tn320.jpg', DOWNLOAD)]
            self.assertEqual(self.picked(*entries), DOWNLOAD)
            self.assertEqual(self.picked(*reversed(entries)), DOWNLOAD)

    def test_no_picture_is_blank(self):
        self.assertEqual(self.picked(self.entry('_tn65.jpg', b'not a picture')), '')

    def test_the_users_timestamp_header_names_the_stored_column(self):
        headers, _, _ = skout.skout_ios_cached_users.__wrapped__(mock.Mock(get_files_found=lambda: []))
        self.assertEqual(headers[0], ('Timestamp (ZTIMESTAMP)', 'datetime'))


if __name__ == '__main__':
    unittest.main()
