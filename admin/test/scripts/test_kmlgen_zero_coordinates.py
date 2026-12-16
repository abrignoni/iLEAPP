"""kmlgen keeps points on the equator and the prime meridian.

kmlgen used to skip a row unless both coordinates were truthy, so a point whose latitude
or longitude is exactly 0 (on the equator, or on the Greenwich meridian) was left out of
the .kml and the _latlong.db sidecar without a word. A point at exactly 0, 0 is still left
out: apps commonly write 0, 0 when they have no fix, as numbers or as text, so a pair of
zeros is skipped whatever mix of numbers and text it is written in. Blank, None and
boolean coordinates are still skipped.
"""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.ilapfuncs import kmlgen  # pylint: disable=wrong-import-position

HEADERS = ['Timestamp', 'Latitude', 'Longitude']


class KmlgenZeroCoordinateTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.report_folder = pathlib.Path(self.tmpdir, 'category', 'artifact')
        self.report_folder.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def plotted(self, rows):
        kmlgen(str(self.report_folder), 'Zero Coordinates', rows, HEADERS)
        db_path = pathlib.Path(self.tmpdir, '_KML Exports', '_latlong.db')
        if not db_path.exists():
            return []
        db = sqlite3.connect(db_path)
        stored = db.execute('SELECT timestamp, latitude, longitude FROM data ORDER BY rowid').fetchall()
        db.close()
        return stored

    def test_point_on_the_equator_or_prime_meridian_is_plotted(self):
        stored = self.plotted([('equator', 0.0, 32.5), ('meridian', 51.4779, 0.0),
                               ('integer zero', 0, -78.5), ('text equator', '0.0', '32.5'),
                               ('zero and text', 0, '-12.25')])
        self.assertEqual(stored, [('equator', '0.0', '32.5'), ('meridian', '51.4779', '0.0'),
                                  ('integer zero', '0', '-78.5'), ('text equator', '0.0', '32.5'),
                                  ('zero and text', '0', '-12.25')])
        kml = pathlib.Path(self.tmpdir, '_KML Exports', 'Zero Coordinates.kml').read_text(encoding='utf-8')
        self.assertEqual(kml.count('<Placemark'), 5)

    def test_zero_zero_blank_and_none_are_still_skipped(self):
        stored = self.plotted([('zero zero', 0.0, 0.0), ('integer zero zero', 0, 0),
                               ('blank', '', 10.0), ('none', 10.0, None), ('kept', 10.0, 20.0)])
        self.assertEqual(stored, [('kept', '10.0', '20.0')])

    def test_zero_zero_in_text_or_mixed_is_skipped(self):
        stored = self.plotted([('text zero zero', '0.0', '0'), ('number then text', 0, '0.0'),
                               ('text then number', '0.0', 0.0), ('kept', 10.0, 20.0)])
        self.assertEqual(stored, [('kept', '10.0', '20.0')])

    def test_zero_beside_a_value_that_is_not_a_number_is_skipped(self):
        stored = self.plotted([('zero and word', 0, 'abc'), ('word and zero', 'abc', 0.0),
                               ('zero and space', 0, ' '), ('space and zero', ' ', '0'),
                               ('zero and out of range', 0, '999'), ('kept', 10.0, 20.0)])
        self.assertEqual(stored, [('kept', '10.0', '20.0')])

    def test_boolean_is_not_a_coordinate(self):
        self.assertEqual(self.plotted([('false', False, 20.0), ('zero and true', 0, True),
                                       ('true and zero', True, 0.0), ('true', True, 20.0)]), [])


if __name__ == '__main__':
    unittest.main()
