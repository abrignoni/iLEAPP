"""A negative field length must fail to decode instead of moving the read position back."""
import pathlib
import subprocess
import sys
import unittest

from google.protobuf.message import DecodeError

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.blackboxprotobuf.lib.types import length_delim, varint  # noqa: E402

# Field 2, length-delimited, with a length of -11: the end is the start of the message.
LOOPING_MESSAGE = bytes.fromhex('12f5ffffffffffffffff01')

DECODE = '''
import sys
from google.protobuf.message import DecodeError
from scripts import blackboxprotobuf
typedef = {'2': {'type': sys.argv[2], 'name': ''}} if sys.argv[2] else None
try:
    blackboxprotobuf.decode_message(bytes.fromhex(sys.argv[1]), typedef)
except DecodeError:
    print('DecodeError')
'''


class TestNegativeLength(unittest.TestCase):
    def test_bytes_and_str_reject_a_negative_length(self):
        for decode in (length_delim.decode_bytes, length_delim.decode_str):
            for length in (-1, -11, -2 ** 63):
                with self.subTest(decode=decode.__name__, length=length), self.assertRaises(DecodeError):
                    decode(bytes(varint.encode_varint(length)) + b'abc', 0)

    def test_message_ends_with_an_error_with_and_without_a_typedef(self):
        # In a child process, because the failure this guards against is a loop without end.
        for field_type in ('', 'bytes', 'str'):
            with self.subTest(field_type=field_type):
                result = subprocess.run(
                    [sys.executable, '-c', DECODE, LOOPING_MESSAGE.hex(), field_type],
                    cwd=REPO_ROOT, capture_output=True, text=True, timeout=20, check=True)
                self.assertEqual(result.stdout.strip(), 'DecodeError')

    def test_other_lengths_decode_as_before(self):
        for decode, text in ((length_delim.decode_bytes, b'abc'), (length_delim.decode_str, 'abc')):
            with self.subTest(decode=decode.__name__):
                self.assertEqual(decode(b'\x03abcd', 0), (text, 4))
                self.assertEqual(decode(b'\x00abcd', 0), (text[:0], 1))
                # A length past the end is left to decode_message, which knows where the message ends.
                self.assertEqual(decode(b'\x7fabc', 0), (text, 128))


if __name__ == '__main__':
    unittest.main()
