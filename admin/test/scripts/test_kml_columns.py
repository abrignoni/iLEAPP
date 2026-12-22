"""An artifact can name columns whose values label its KML points."""
import pathlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import ilapfuncs  # pylint: disable=wrong-import-position

HEADERS = ['Point Time', 'Latitude', 'Longitude', 'Recording', 'Track ID']
NOON = datetime(2024, 5, 1, 12, tzinfo=timezone.utc)
KML = '{http://www.opengis.net/kml/2.2}'


class KmlColumnsTest(unittest.TestCase):

    def points(self, rows, *columns):
        """(name, description) of each point written for the rows."""
        with tempfile.TemporaryDirectory() as folder:
            report_folder = pathlib.Path(folder, 'category', 'artifact')
            report_folder.mkdir(parents=True)
            ilapfuncs.kmlgen(str(report_folder), 'Tracks', rows, HEADERS, *columns)
            tree = ET.parse(pathlib.Path(folder, '_KML Exports', 'Tracks.kml'))
        return [(mark.findtext(f'{KML}name'), mark.findtext(f'{KML}description'))
                for mark in tree.iter(f'{KML}Placemark')]

    def test_columns_are_added_to_the_description(self):
        # Escaped there because viewers render a description as HTML; a name is plain text.
        rows = [(NOON, 1.5, 2.5, 'Loop <A> & B', 7), ('', 1.5, 2.5, 'Loop <A> & B', 0)]
        self.assertEqual(self.points(rows, ('Recording', 'Track ID')), [
            (str(NOON), f'Point Time: {NOON} - Tracks - Recording: Loop &lt;A&gt; &amp; B - Track ID: 7'),
            ('Loop <A> & B', 'Timestamp: N/A - Tracks - Recording: Loop &lt;A&gt; &amp; B - Track ID: 0')])

    def test_an_empty_or_unknown_column_is_left_out(self):
        rows = [('', 1.5, 2.5, None, 7), ('', 1.5, 2.5, '', '')]
        self.assertEqual(self.points(rows, ('Recording', 'Track ID', 'Absent')), [
            ('7', 'Timestamp: N/A - Tracks - Track ID: 7'), ('N/A', 'Timestamp: N/A - Tracks')])

    def test_points_are_unchanged_without_the_option(self):
        rows = [(NOON, 1.5, 2.5, 'Loop', 7), ('', 1.5, 2.5, 'Loop', 7)]
        self.assertEqual(self.points(rows), [(str(NOON), f'Point Time: {NOON} - Tracks'),
                                             ('N/A', 'Timestamp: N/A - Tracks')])

    def test_the_artifact_block_reaches_the_kml_writer(self):
        block = {'name': 'Tracks', 'category': 'Test', 'output_types': ['kml'],
                 'kml_columns': ('Recording',)}

        def tracks(_files, _folder, _seeker, _wrap, _offset):
            return HEADERS, [('', 1.5, 2.5, 'Loop', 7)], ''
        tracks.__globals__['__artifacts_v2__'] = {'tracks': block}
        self.addCleanup(tracks.__globals__.pop, '__artifacts_v2__')
        with tempfile.TemporaryDirectory() as folder, \
                mock.patch.object(ilapfuncs, 'kmlgen') as writer, \
                mock.patch.object(ilapfuncs, 'logfunc'):
            ilapfuncs.artifact_processor(tracks)([], folder, None, False, 'UTC')
        self.assertEqual(writer.call_args.args[-1], ('Recording',))


if __name__ == '__main__':
    unittest.main()
