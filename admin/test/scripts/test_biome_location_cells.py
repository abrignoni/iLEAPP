"""Location cells: the first event of a group is joined to the count of the same group."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import biomeApplePaySecurity as module  # noqa: E402

KEYED = 'locationhashedcoordinatesmatview_keyedFirstMatchingRecord'
PLACES = ('home', 'work', 'school', 'gym')
CELLS = ('300meters', '2500meters', '156kilometers')


class LocationCells(unittest.TestCase):
    def test_first_event_and_count(self):
        columns = (['eventtimestamp', 'speedbucket', 'altitudebucket', 'floor', 'group_by_key_date']
                   + [f'distancebucketfrom{place}' for place in PLACES]
                   + [f'distancefrom{place}ofcurrentlocationinmeters' for place in PLACES]
                   + [f'locationhashat{cell}' for cell in CELLS]
                   + [f'group_by_key_locationhashat{cell}' for cell in CELLS])
        big = 9223372036854775807
        first = dict.fromkeys(columns)
        first.update(eventtimestamp=86410.5, group_by_key_date=86400.0, distancebucketfromhome=3,
                     distancefromhomeofcurrentlocationinmeters=120.5)
        for prefix in ('', 'group_by_key_'):
            first.update({f'{prefix}locationhashat300meters': big, f'{prefix}locationhashat2500meters': -5,
                          f'{prefix}locationhashat156kilometers': 7})
        uncounted = dict(first, eventtimestamp=172810.0, group_by_key_date=172800.0)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / module.DB_BASENAME
            db = sqlite3.connect(path)
            db.execute(f'CREATE TABLE {KEYED} ({", ".join(columns)})')
            for row in (uncounted, first):
                db.execute(f'INSERT INTO {KEYED} VALUES ({", ".join("?" * len(columns))})', [row[c] for c in columns])
            db.execute('CREATE TABLE locationhashedcoordinatesmatview (date, locationhashat300meters, '
                       'locationhashat2500meters, locationhashat156kilometers, locationhashcount)')
            db.execute('INSERT INTO locationhashedcoordinatesmatview VALUES (86400.0, ?, -5, 7, 4)', (big,))
            db.commit()
            db.close()
            context = mock.Mock()
            context.get_files_found.return_value = [str(path)]
            headers, rows, source = module.biomeDbLocationCells.__wrapped__(context)
        self.assertEqual(source, str(path))
        self.assertEqual({len(row) for row in rows}, {len(headers)})
        self.assertEqual([row[-1] for row in rows], [4, None])
        self.assertEqual((rows[0][1], rows[0][5]), (3, 'home 120.5'))
        self.assertEqual(rows[0][9:12], (str(big), '-5', '7'))


if __name__ == '__main__':
    unittest.main()
