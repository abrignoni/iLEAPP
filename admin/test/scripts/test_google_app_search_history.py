"""googleAppSearches and googleAppBrowseHistory read Library/GoogleMobile/searchhistory.db.

The databases are synthetic, built here, so no value comes from an extraction. The cases are
two app containers contributing rows and one empty store, a suggestion row,
the URL rebuilt with and without a port and query, a -wal sidecar (not read as a database) and
a database without the tables (no source or rows), the path patterns (fnmatch, with a decoy).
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
            con.execute('CREATE TABLE browse_history_v2 (created, accessed, scheme, host, port INT32, path, '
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

        self.assertEqual(headers[-1], 'User (as stored)')
        self.assertEqual([(row[2], row[5], row[6]) for row in rows],
                         [('weather', '', 'u1'),
                          ('news', 'https://news.example/', 'u1'),
                          ('maps', '', 'u2')])
        self.assertEqual(str(rows[0][0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(str(rows[0][1])[:19], '2023-11-14 22:14:20')
        self.assertEqual(rows[1][1], '')
        self.assertEqual(source, '\n'.join([one, two]))

    def test_web_history_url(self):
        path = self._db('AAAA', pages=[
            (1_700_000_000, 1_700_000_000, 'https', 'example.org', 8443, '/a', 'q=1', 'Title', 3, 'u1'),
            (1_700_000_100, 1_700_000_100, 'http', 'example.net', -1, '/', None, None, 1, 'u1'),
            (1_700_000_200, 1_700_000_200, 'https', 'example.com', -1, '/b', '?n=1', None, 1, 'u1'),
            (1_700_000_300, 1_700_000_300, 'https', None, None, '/c', None, 'No host', 1, 'u1')])
        _, rows, _ = module.googleAppBrowseHistory.__wrapped__(self._context([path]))
        self.assertEqual([row[2] for row in rows], [
            'https://example.org:8443/a?q=1', 'http://example.net/', 'https://example.com/b?n=1', ''])

    def test_ipv6_hosts_and_out_of_range_port(self):
        path = self._db('AAAA', pages=[
            (1, 2, 'https', '2001:db8::1', 8443, '/a', '?a=1', None, 1, ''),
            (2, 3, 'https', '[2001:db8::2]', -1, '/b', '', None, 1, ''),
            (3, 4, 'https', 'example.org', 65536, '/c', None, None, 1, '')])
        _, rows, _ = module.googleAppBrowseHistory.__wrapped__(self._context([path]))
        self.assertEqual([row[2] for row in rows], [
            'https://[2001:db8::1]:8443/a?a=1', 'https://[2001:db8::2]/b', 'https://example.org/c'])

    def test_missing_columns_and_empty_store(self):
        path = self._db('AAAA', searches=[(1, 2, 'weather', 1, 'search', None, '')],
                        pages=[(1, 2, 'https', 'example.org', -1, '/', '', 'title', 1, '')])
        empty = self._db('BBBB')
        con = sqlite3.connect(path)
        try:
            con.executescript('ALTER TABLE search_history DROP COLUMN suggestnav_url;'
                              'ALTER TABLE browse_history_v2 DROP COLUMN title;')
        finally:
            con.close()
        for artifact, value in ((module.googleAppSearches, 'weather'),
                                (module.googleAppBrowseHistory, 'https://example.org/')):
            _, rows, source = artifact.__wrapped__(self._context([path, empty]))
            self.assertEqual([row[2] for row in rows], [value])
            self.assertEqual(source, path)

    def test_a_database_without_the_tables(self):
        path = self._db('CCCC', tables=False)
        _, rows, source = module.googleAppSearches.__wrapped__(self._context([path]))
        self.assertEqual(list(rows), [])
        self.assertEqual(source, '')

    def test_the_path_patterns(self):
        real = 'x/' + DB.format('AAAA')
        elsewhere = 'x/mobile/Documents/GoogleMobile/searchhistory.db'
        self.assertEqual(module._dbs(self._context([elsewhere, real])), [real])  # pylint: disable=protected-access
        decoy = real.replace('GoogleMobile', 'GoogleMobile.decoy')
        for name, artifact in module.__artifacts_v2__.items():
            patterns = artifact['paths']
            self.assertTrue(any(fnmatch.fnmatch(real, p) for p in patterns), name)
            for suffix in ('-wal', '-shm', '-journal'):
                self.assertTrue(any(fnmatch.fnmatch(real + suffix, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(real + '.bak', p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(elsewhere, p) for p in patterns), name)


if __name__ == '__main__':
    unittest.main()
