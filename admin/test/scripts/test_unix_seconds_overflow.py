"""An integer past the date range leaves the converted time blank instead of raising."""
import unittest

from scripts.artifacts import uberClient, uberPlaces


class UnixSecondsOverflowTest(unittest.TestCase):
    def test_milliseconds_value_is_blank(self):
        for module in (uberClient, uberPlaces):
            convert = module._unix_seconds_to_utc  # pylint: disable=protected-access
            self.assertEqual(convert(1719990239000), '')
            self.assertEqual(convert(1719990239).year, 2024)


if __name__ == '__main__':
    unittest.main()
