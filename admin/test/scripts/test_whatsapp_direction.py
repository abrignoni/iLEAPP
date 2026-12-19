"""Direction in WhatsApp - Messages: blank on system rows and on a ZISFROMME that is not 0 or 1."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import whatsApp as parser  # noqa: E402  # pylint: disable=wrong-import-position


class WhatsAppDirectionTests(unittest.TestCase):
    def test_message_rows_follow_the_stored_flag(self):
        self.assertEqual(parser._direction(1, 0), 'Outgoing')  # pylint: disable=protected-access
        self.assertEqual(parser._direction(0, 0), 'Incoming')  # pylint: disable=protected-access

    def test_system_rows_are_blank(self):
        for message_type in (10, 28):
            for is_from_me in (0, 1, None):
                with self.subTest(message_type=message_type, is_from_me=is_from_me):
                    self.assertEqual(parser._direction(is_from_me, message_type), '')  # pylint: disable=protected-access

    def test_other_flag_values_are_blank(self):
        for is_from_me in (None, 2, '1'):
            with self.subTest(is_from_me=is_from_me):
                self.assertEqual(parser._direction(is_from_me, 0), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
