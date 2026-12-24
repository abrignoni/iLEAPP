"""Ph006 reports viewed and played assets. The stores are synthetic, one asset each, read as iOS 16.0 to 26.5.2."""
import contextlib
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import Ph006ViewedPlayData as parser

FUNCTIONS = (parser.Ph006_1ViewandPlayDataPhDaPsql, parser.Ph006_2ViewandPlayDataSyndPL,
             parser.Ph006_3ViewandPlayDataGenPlayPsql)
VIEWED = 700000000          # seconds since 2001-01-01, 2023-03-08 20:26:40 UTC
MODIFIED = '2001-01-01 00:00:00'        # the modification date every synthetic asset holds


class TestPhotosViewedPlayed(unittest.TestCase):

    def _rows(self, function, ios, attributes):
        """Rows, as header to value, for one asset with the given attribute columns."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'Photos.sqlite'
            with contextlib.closing(sqlite3.connect(path)) as db:
                db.execute('CREATE TABLE ZASSET (Z_PK INTEGER, ZADDITIONALATTRIBUTES INTEGER, '
                           'ZMASTER INTEGER, ZMODIFICATIONDATE TIMESTAMP)')
                db.execute('CREATE TABLE ZCLOUDMASTER (Z_PK INTEGER)')
                db.execute(f'CREATE TABLE ZADDITIONALASSETATTRIBUTES (Z_PK INTEGER, {", ".join(attributes)})')
                db.execute('INSERT INTO ZASSET VALUES (1, 1, NULL, 0)')
                db.execute(f'INSERT INTO ZADDITIONALASSETATTRIBUTES VALUES (1{", ?" * len(attributes)})',
                           tuple(attributes.values()))
                db.commit()
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_report_folder=lambda: directory)
            with patch.object(parser.iOS, 'get_version', return_value=ios), \
                    patch('scripts.ilapfuncs.logfunc'):
                headers, rows, _ = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        # the position number in a header differs by version, so it is left off
        return [dict(zip((re.sub(r'-\d+$', '', name) for name in names), row)) for row in rows]

    def test_a_store_without_the_viewed_date_still_reports_its_counts(self):
        for function in FUNCTIONS[:2]:
            for ios in ('16.1.1', '16.3', '17.0'):
                with self.subTest(function=function.__name__, ios=ios):
                    row, = self._rows(function, ios, {'ZVIEWCOUNT': 2})
                    self.assertEqual(row['zAddAssetAttr- View Count'], 2)
                    self.assertIsNone(row['zAddAssetAttr-Last Viewed Date'])

    def test_the_viewed_date_that_selects_a_row_is_shown_from_ios_16(self):
        for function in FUNCTIONS[:2]:
            with self.subTest(function=function.__name__):
                row, = self._rows(function, '16.5', {'ZLASTVIEWEDDATE': VIEWED, 'ZVIEWCOUNT': 0})
                self.assertEqual(row['zAddAssetAttr-Last Viewed Date'], '2023-03-08 20:26:40')

    def test_below_16_6_a_row_leads_with_its_modification_date(self):
        for function in FUNCTIONS[:2]:
            for ios in ('16.0', '16.1.1', '16.5.1'):
                for viewed in ({}, {'ZLASTVIEWEDDATE': None}, {'ZLASTVIEWEDDATE': VIEWED}):
                    with self.subTest(function=function.__name__, ios=ios, viewed=viewed):
                        row, = self._rows(function, ios, {'ZVIEWCOUNT': 1, **viewed})
                        date = '2023-03-08 20:26:40' if viewed.get('ZLASTVIEWEDDATE') else None
                        self.assertEqual(list(row.items())[:2],
                                         [('zAsset-Modification Date', MODIFIED),
                                          ('zAddAssetAttr-Last Viewed Date', date)])

    def test_from_16_6_a_row_leads_with_its_viewed_date(self):
        for function in FUNCTIONS[:2]:
            for ios in ('16.6', '17.0', '18.0'):
                with self.subTest(function=function.__name__, ios=ios):
                    row, = self._rows(function, ios, {'ZLASTVIEWEDDATE': VIEWED, 'ZVIEWCOUNT': 1})
                    self.assertEqual(list(row)[:2], ['zAddAssetAttr-Last Viewed Date',
                                                     'zAsset-Modification Date'])

    def test_view_presentation_is_the_stored_value(self):
        for function in FUNCTIONS:
            for ios in ('18.0', '26.5.2'):
                for value in (0, 1, 7):
                    with self.subTest(function=function.__name__, ios=ios, value=value):
                        row, = self._rows(function, ios, {'ZLASTVIEWEDDATE': VIEWED,
                                                          'ZVIEWPRESENTATION': value})
                        self.assertEqual(row['zAddAssetAttr.View_Presentation'], value)

    def test_an_asset_with_no_count_and_no_date_is_left_out(self):
        for function in FUNCTIONS:
            with self.subTest(function=function.__name__):
                self.assertEqual(self._rows(function, '18.0', {'ZLASTVIEWEDDATE': None,
                                                               'ZVIEWCOUNT': 0}), [])


if __name__ == '__main__':
    unittest.main()
