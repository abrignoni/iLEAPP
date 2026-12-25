"""New York Times recently viewed list, on a synthetic store with invented values."""
import plistlib
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts.nytimes import nytimes_recently_viewed

_UID = plistlib.UID


def _archive(value):
    """An NSKeyedArchiver plist of nested lists, dictionaries, texts, numbers and naive UTC dates."""
    objects = ['$null', {'$classname': 'NSArray', '$classes': ['NSArray', 'NSObject']},
               {'$classname': 'NSDictionary', '$classes': ['NSDictionary', 'NSObject']},
               {'$classname': 'NSDate', '$classes': ['NSDate', 'NSObject']}]

    def add(item):
        if isinstance(item, list):
            item = {'$class': _UID(1), 'NS.objects': [add(entry) for entry in item]}
        elif isinstance(item, dict):
            item = {'$class': _UID(2), 'NS.keys': [add(key) for key in item],
                    'NS.objects': [add(entry) for entry in item.values()]}
        elif isinstance(item, datetime):
            item = {'$class': _UID(3), 'NS.time': (item - datetime(2001, 1, 1)).total_seconds()}
        objects.append(item)
        return _UID(len(objects) - 1)

    root = add(value)
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': root},
                           '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


class RecentlyViewed(unittest.TestCase):
    def test_last_updated_is_the_date_in_the_entrys_own_copy(self):
        archive = _archive({'maximumNumberOfRecentEntries': 5, 'items': [
            {'readDate': datetime(2026, 1, 2, 3, 4, 5),
             'shortForm': {'headline': 'Synthetic headline', 'lastUpdateDate': datetime(2026, 1, 1, 2, 3, 4)}}]})
        with tempfile.TemporaryDirectory() as folder:
            store = Path(folder) / 'productionNewsreaderDatabase.sqlite'
            db = sqlite3.connect(store)
            db.execute('CREATE TABLE database2 (rowid INTEGER PRIMARY KEY, collection, key, data)')
            db.execute("INSERT INTO database2 VALUES (1, 'RecentlyViewedList', 'synthetic', ?)", (archive,))
            db.commit()
            db.close()
            headers, rows, _ = nytimes_recently_viewed.__wrapped__(
                SimpleNamespace(get_files_found=lambda: [str(store)]))
        self.assertIn(('Last Updated (entry copy)', 'datetime'), headers)
        self.assertEqual(len(rows), 1)
        row = dict(zip([header if isinstance(header, str) else header[0] for header in headers], rows[0], strict=True))
        self.assertEqual((row['Read Date'], row['Headline'], row['Last Updated (entry copy)']),
                         (datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc), 'Synthetic headline',
                          datetime(2026, 1, 1, 2, 3, 4, tzinfo=timezone.utc)))


if __name__ == '__main__':
    unittest.main()
