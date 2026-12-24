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
    genre_id, track_number);
CREATE TABLE item_extra (item_pid INTEGER PRIMARY KEY, title, media_kind, location, total_time_ms,
    file_size, year, description_long, copyright);
CREATE TABLE item_store (item_pid INTEGER PRIMARY KEY, date_purchased, account_id, store_item_id,
    purchase_history_id);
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
            db.execute('INSERT INTO item VALUES (?, 0, 0, 0, 0, 0)', (pid,))
            db.execute("INSERT INTO item_extra VALUES (?, ?, 1, '', 0, 0, 0, '', '')",
                       (pid, f'Title {pid}'))
            db.execute('INSERT INTO item_store VALUES (?, 0, 0, 0, 0)', (pid,))
        db.executemany('INSERT INTO artwork_token VALUES (?2, ?3, 1, ?1, 0)', TOKENS)
        db.executemany('INSERT INTO _MLDatabaseProperties VALUES (?, ?)',
                       (('Binary', b'\x00\x01\xab\xff'), ('Text', '0001')))
        db.commit()
        db.close()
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

    def test_a_binary_property_is_shown_as_hex_and_text_as_stored(self):
        _, rows, _ = module.mediaLibraryInfo.__wrapped__(Context)

        self.assertEqual(rows, [('Binary', '0001abff'), ('Text', '0001')])


if __name__ == '__main__':
    unittest.main()
