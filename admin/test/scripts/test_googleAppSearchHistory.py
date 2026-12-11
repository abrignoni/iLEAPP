"""googleAppSearches and googleAppBrowseHistory read Library/GoogleMobile/searchhistory.db.

The databases are synthetic, built here, so no value comes from an extraction. The cases are
two app containers each holding the database (both read, Source File apart), a suggestion row,
the URL rebuilt with and without a port and query, a -wal sidecar (not read as a database) and
a database without the tables (path kept, no rows), the path patterns (fnmatch, with a decoy).
"""
import fnmatch
import os
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import googleAppSearchHistory as module

DB = 'mobile/Containers/Data/Application/{}/Library/GoogleMobile/searchhistory.db'


class GoogleAppSearchHistoryTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, guid, searches=(), pages=(), tables=True):
        path = self.root / DB.format(guid)
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        if tables:
            con.execute('CREATE TABLE search_history (created, accessed, query, hitcount, type, '
                        'suggestnav_url, user)')
            con.execute('CREATE TABLE browse_history_v2 (created, accessed, scheme, host, port, path, '
                        'query, title, hitcount, user)')
            con.executemany('INSERT INTO search_history VALUES (?, ?, ?, ?, ?, ?, ?)', searches)
            con.executemany('INSERT INTO browse_history_v2 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', pages)
        con.commit()
        con.close()
        return str(path)

    def _rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, '/')

    def _context(self, paths):
        return SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)

    def test_searches_from_every_container(self):
        one = self._db('AAAA', searches=[
            (1_700_000_000, 1_700_000_060, 'weather', 2, 'com.google.mobile.history', None, 'u1'),
            (1_700_000_100, 0, 'news', 1, 'com.google.mobile.historynavsuggest', 'https://news.example/', 'u1')])
        two = self._db('BBBB', searches=[(1_700_000_200, None, 'maps', 1, 'com.google.mobile.history', None, 'u2')])
        wal = pathlib.Path(one + '-wal')
        wal.write_bytes(b'')

        headers, rows, source = module.googleAppSearches.__wrapped__(self._context([str(wal), two, one]))

        self.assertEqual(headers[-1], 'Source File')
        self.assertEqual([(row[2], row[5], row[6], row[7]) for row in rows],
                         [('weather', '', 'u1', self._rel(one)),
                          ('news', 'https://news.example/', 'u1', self._rel(one)),
                          ('maps', '', 'u2', self._rel(two))])
        self.assertEqual(str(rows[0][0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(str(rows[0][1])[:19], '2023-11-14 22:14:20')
        self.assertEqual(rows[1][1], '')
        self.assertEqual(source, '\n'.join([one, two]))

    def test_web_history_url(self):
        path = self._db('AAAA', pages=[
            (1_700_000_000, 1_700_000_000, 'https', 'example.org', 8443, '/a', 'q=1', 'Title', 3, 'u1'),
            (1_700_000_100, 1_700_000_100, 'http', 'example.net', -1, '/', None, None, 1, 'u1'),
            (1_700_000_200, 1_700_000_200, 'https', 'example.com', '8443', '/', None, None, 1, 'u1'),
            (1_700_000_300, 1_700_000_300, 'https', 'example.com', '\u00b2', '/b', None, None, 1, 'u1'),
            (1_700_000_400, 1_700_000_400, 'https', 'example.com', '0000443', '/c', None, None, 1, 'u1'),
            (1_700_000_500, 1_700_000_500, 'https', 'example.com', '123456', '/d', None, None, 1, 'u1'),
            (1_700_000_600, 1_700_000_600, 'https', None, None, '/e', None, 'No host', 1, 'u1')])
        _, rows, _ = module.googleAppBrowseHistory.__wrapped__(self._context([path]))
        self.assertEqual([(row[2], row[3], row[4]) for row in rows],
                         [('https://example.org:8443/a?q=1', 'Title', 3), ('http://example.net/', '', 1),
                          ('https://example.com:8443/', '', 1), ('https://example.com/b', '', 1),
                          ('https://example.com:443/c', '', 1), ('https://example.com/d', '', 1),
                          ('', 'No host', 1)])

    def test_a_database_without_the_tables(self):
        path = self._db('CCCC', tables=False)
        _, rows, source = module.googleAppSearches.__wrapped__(self._context([path]))
        self.assertEqual(list(rows), [])
        self.assertEqual(source, path)

    def test_the_path_patterns(self):
        real = 'x/' + DB.format('AAAA')
        elsewhere = 'x/mobile/Documents/GoogleMobile/searchhistory.db'
        self.assertEqual(module._dbs(self._context([elsewhere, real])), [real])  # pylint: disable=protected-access
        decoy = real.replace('GoogleMobile', 'GoogleMobile.decoy')
        for name, artifact in module.__artifacts_v2__.items():
            patterns = artifact['paths']
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(elsewhere, p) for p in patterns), name)


if __name__ == '__main__':
    unittest.main()
