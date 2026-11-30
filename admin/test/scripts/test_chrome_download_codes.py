"""Label the stored Chromium downloads codes, and keep the number of any code with no label.

The codes are from Chromium's download_constants.h, download_danger_type.h and
download_interrupt_reason_values.h.
"""
import pathlib
import sqlite3
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import chrome as parser  # pylint: disable=wrong-import-position


def decode(state, danger_type, interrupt_reason):
    con = sqlite3.connect(':memory:')
    # The column types of Chromium's downloads table.
    con.execute('CREATE TABLE downloads (state INTEGER NOT NULL, danger_type INTEGER NOT NULL, '
                'interrupt_reason INTEGER NOT NULL)')
    con.execute('INSERT INTO downloads VALUES (?, ?, ?)', (state, danger_type, interrupt_reason))
    return con.execute(f'SELECT {parser._DOWNLOAD_STATE_SQL}, {parser._DOWNLOAD_DANGER_TYPE_SQL}, '  # pylint: disable=protected-access
                       f'{parser._DOWNLOAD_INTERRUPT_REASON_SQL} FROM downloads').fetchone()  # pylint: disable=protected-access


class DownloadCodes(unittest.TestCase):
    def test_forced_save_to_cloud(self):
        self.assertEqual(decode(4, 24, 51), ('Interrupted', 'Forced Save to Google Drive', 'Local Download Blocked'))
        self.assertEqual(decode(4, 25, 51), ('Interrupted', 'Forced Save to OneDrive', 'Local Download Blocked'))

    def test_codes_added_with_the_cloud_ones(self):
        self.assertEqual(decode(1, 19, 14)[1:], ('Dangerous Account Compromise', 'File Hash Mismatch'))
        self.assertEqual(decode(1, 20, 15)[1:], ('Deep Scan Failed', 'File Same As Source'))
        self.assertEqual(decode(1, 21, 24)[1:], ('Prompt For Local Password Scanning', 'Invalid Network Request'))
        self.assertEqual(decode(1, 22, 0)[1], 'Pending Local Password Scan')
        self.assertEqual(decode(1, 23, 0)[1], 'Blocked - Scan Failed')

    def test_zero_stays_blank(self):
        self.assertEqual(decode(1, 0, 0), ('Complete', '', ''))

    def test_value_with_no_label_keeps_its_number(self):
        self.assertEqual(decode(9, 99, 77), ('Unknown (9)', 'Unknown (99)', 'Unknown (77)'))


if __name__ == '__main__':
    unittest.main()
