"""Bumble: the stored server error text and the media object kinds of a message."""
import unittest

from scripts import blackboxprotobuf
from scripts.artifacts import bumble


def error_object(fields):
    types = {number: {'type': 'int' if isinstance(value, int) else 'bytes', 'name': ''}
             for number, value in fields.items()}
    data = blackboxprotobuf.encode_message(fields, types)
    return {'$0': 'BMServerErrorMessage', '$1': {'NS.data': bytes(data)}}


class BumbleMessageStateTests(unittest.TestCase):
    def test_server_error_text(self):
        error = error_object({'1': b'40', '2': b'Example detail', '5': b'Example title', '6': 449})
        self.assertEqual(bumble._server_error(error), 'Example title - Example detail')  # pylint: disable=protected-access

    def test_server_error_without_readable_text_is_still_reported(self):
        cut = error_object({'2': b'Example detail'})
        cut['$1']['NS.data'] = cut['$1']['NS.data'][:-3]
        for error in (error_object({'6': 449}), error_object({'2': b'\xff\xfe'}), cut, {'$1': None}, {}):
            with self.subTest(error=error):
                self.assertEqual(bumble._server_error(error), 'Present, text not decoded')  # pylint: disable=protected-access

    def test_no_server_error(self):
        for value in ('', None, '$null'):
            self.assertEqual(bumble._server_error(value), '')  # pylint: disable=protected-access

    def test_media_kind(self):
        cases = ((({}), ''),
                 ({'self.gifMessageInfo': '', 'self.video': ''}, ''),
                 ({'self.gifMessageInfo': {'$0': 'x'}}, 'GIF'),
                 ({'self.video': {'$0': 'x'}}, 'Video'),
                 ({'self.mediaContent': {'self.photoItem': {'a': 1}}}, 'Photo'),
                 ({'self.mediaContent': {'self.photoItem': ''}}, ''))
        for plist, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(bumble._media_kind(plist), expected)  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
