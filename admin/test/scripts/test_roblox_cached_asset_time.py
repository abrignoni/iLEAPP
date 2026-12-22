"""Roblox cached assets: an atime too small to be a time is left blank, not shown as a date in 1970."""
import datetime
import unittest

from scripts.artifacts import roblox as module


class RobloxAccessTimeTests(unittest.TestCase):
    def test_a_unix_millisecond_time_is_converted(self):
        self.assertEqual(module._access_time(1700000000000),  # pylint: disable=protected-access
                         datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc))

    def test_a_value_that_is_not_a_time_is_blank(self):
        for value in (0, 3, 10 ** 12 - 1, -1, None, '', 'x'):
            with self.subTest(value=value):
                self.assertEqual(module._access_time(value), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
