"""Media Library reports one row per item, and binary property values as hex.

The database is synthetic: it holds only the tables and columns the query reads.
"""
import pathlib
import sqlite3
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.artifacts import mediaLibrary as module  # pylint: disable=wrong-import-position

RELATIVE = 'private/var/mobile/Media/iTunes_Control/iTunes/MediaLibrary.sqlitedb'
SCHEMA = '''
CREATE TABLE item (item_pid INTEGER PRIMARY KEY, album_pid, album_artist_pid, composer_pid,
    genre_id, track_number, item_artist_pid, base_location_id, date_added, date_downloaded);
CREATE TABLE item_extra (item_pid INTEGER PRIMARY KEY, title, media_kind, location, total_time_ms,
    file_size, year, description_long, copyright, content_rating);
CREATE TABLE item_store (item_pid INTEGER PRIMARY KEY, date_purchased, account_id, store_item_id,
    purchase_history_id);
CREATE TABLE item_stats (item_pid INTEGER PRIMARY KEY, date_played, play_count_user,
    play_count_recent);
CREATE TABLE base_location (base_location_id INTEGER PRIMARY KEY, path);
CREATE TABLE item_artist (item_artist_pid INTEGER PRIMARY KEY, item_artist);
CREATE TABLE item_playback (item_pid INTEGER PRIMARY KEY, format);
CREATE TABLE item_video (item_pid INTEGER PRIMARY KEY, extended_content_rating, movie_info);
CREATE TABLE album (album_pid INTEGER PRIMARY KEY, album);
CREATE TABLE album_artist (album_artist_pid INTEGER PRIMARY KEY, album_artist);
CREATE TABLE composer (composer_pid INTEGER PRIMARY KEY, composer);
CREATE TABLE genre (genre_id INTEGER PRIMARY KEY, genre);
CREATE TABLE artwork_token (artwork_token TEXT, artwork_source_type INTEGER, artwork_type INTEGER,
    entity_pid INTEGER, entity_type INTEGER);
CREATE TABLE _MLDatabaseProperties (key TEXT PRIMARY KEY, value TEXT);
'''
# (item, token, artwork_source_type). The later source type is inserted first.
TOKENS = ((1, 'https://example.com/art', 600), (1, 'local/one', 200), (2, 'local/two', 200))


class MediaLibraryTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(Context.clear)
        staged = pathlib.Path(folder.name, RELATIVE)
        staged.parent.mkdir(parents=True)
        db = sqlite3.connect(staged)
        db.executescript(SCHEMA)
        for pid in (1, 2, 3):
            db.execute('INSERT INTO item VALUES (?, 0, 0, 0, 0, 0, 0, 0, 0, 0)', (pid,))
            db.execute("INSERT INTO item_extra VALUES (?, ?, 1, '', 0, 0, 0, '', '', 0)",
                       (pid, f'Title {pid}'))
            db.execute('INSERT INTO item_store VALUES (?, 0, 0, 0, 0)', (pid,))
        db.executemany('INSERT INTO artwork_token VALUES (?2, ?3, 1, ?1, 0)', TOKENS)
        db.executemany('INSERT INTO _MLDatabaseProperties VALUES (?, ?)',
                       (('Binary', b'\x00\x01\xab\xff'), ('Text', '0001')))
        db.executescript('''
            UPDATE item SET item_artist_pid = 7, base_location_id = 9, date_added = 86400,
                date_downloaded = 172800.5 WHERE item_pid = 2;
            UPDATE item_extra SET location = 'file.m4a', content_rating = 1 WHERE item_pid = 2;
            INSERT INTO item_stats VALUES (2, 259200.25, 4, 6), (3, 0, 0, 0);
            INSERT INTO base_location VALUES (0, ''), (9, 'Music/Example');
            INSERT INTO item_artist VALUES (7, 'Track Artist');
        ''')
        db.commit()
        db.close()
        self.staged = staged
        Context.clear()
        Context.set_data_folder(folder.name)
        Context.set_files_found([str(staged)])

    def test_an_item_with_two_artwork_tokens_is_one_row(self):
        headers, rows, _ = module.mediaLibrary.__wrapped__(Context)

        title, artwork = headers.index('Title'), headers.index('Artwork')
        self.assertEqual([(row[title], row[artwork]) for row in rows], [
            ('Title 1', 'local/one | https://example.com/art'),
            ('Title 2', 'local/two'),
            ('Title 3', None),
        ])

    def test_times_play_count_folder_rating_and_item_artist_are_reported(self):
        headers, rows, _ = module.mediaLibrary.__wrapped__(Context)

        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(headers[:4], tuple((name, 'datetime') for name in (
            'Last Played', 'Date Downloaded', 'Date Added', 'Date Purchased')))
        wanted = ('Title', 'Date Added', 'Date Downloaded', 'Last Played', 'Play Count',
                  'Recent Play Count', 'File', 'Folder', 'Item Artist', 'Item Content Rating (as stored)')
        self.assertEqual([tuple(row[names.index(name)] for name in wanted) for row in rows], [
            ('Title 1', None, None, None, None, None, '', '', None, 0),  # no item_stats row
            ('Title 2', '2001-01-02 00:00:00', '2001-01-03 00:00:00', '2001-01-04 00:00:00', 4, 6,
             'file.m4a', 'Music/Example', 'Track Artist', 1),
            ('Title 3', None, None, None, 0, 0, '', '', None, 0),
        ])

    def test_a_schema_without_date_downloaded_keeps_its_rows(self):
        db = sqlite3.connect(self.staged)
        db.execute('ALTER TABLE item DROP COLUMN date_downloaded')
        db.commit()
        db.close()

        headers, rows, _ = module.mediaLibrary.__wrapped__(Context)

        downloaded = headers.index(('Date Downloaded', 'datetime'))
        self.assertEqual([row[downloaded] for row in rows], [None, None, None])

    def test_a_binary_property_is_shown_as_hex_and_text_as_stored(self):
        _, rows, _ = module.mediaLibraryInfo.__wrapped__(Context)

        self.assertEqual(rows, [('Binary', '0001abff'), ('Text', '0001')])


if __name__ == '__main__':
    unittest.main()
