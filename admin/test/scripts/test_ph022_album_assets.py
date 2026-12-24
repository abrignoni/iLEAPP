"""Ph022 reports each stored value under its own header, with hidden state and entity name (synthetic stores)."""
import ast
import re
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import Ph022AssetsInNonSharedAlbums as parser

NAME = 'Ph022AssetsinNonSharedAlbumsPhDaPsql'
# One iOS version for each query, in source order.
VERSIONS = ('11.4', '12.4', '13.3.1', '14.3', '15.0.2', '16.5', '17.6.1', '18.3.2', '26.2.1')
ALBUM_ENTITY = 41


def queries():
    """The query literals of the module, in source order."""
    tree = ast.parse(Path(parser.__file__).read_text(encoding='utf-8'))
    found = [node for node in ast.walk(tree) if isinstance(node, ast.Constant)
             and isinstance(node.value, str) and 'WHERE zGenAlbum.ZKIND = 2' in node.value]
    return [node.value for node in sorted(found, key=lambda node: node.lineno)]


def write_store(path, query, primary_key=True, entity_name='Album'):
    """Two assets, the second one hidden, in one album of kind 2 under one parent folder."""
    tables = dict((alias, table) for table, alias in re.findall(r'(?:FROM|JOIN) (Z\w+) (\w+)', query))
    columns = {table: {'Z_PK', 'ZHIDDEN'} for table in tables.values()}
    for alias, column in re.findall(r'\b(\w+)\.(Z\w+)', query):
        columns[tables[alias]].add(column)
    asset, attributes = tables['zAsset'], tables['zAddAssetAttr']
    join = next(table for alias, table in tables.items() if re.fullmatch(r'z\d+Assets', alias))
    lists = next(table for alias, table in tables.items() if re.fullmatch(r'z\d+AlbumLists', alias))

    def link(table, suffix):
        return next(column for column in columns[table] if re.fullmatch(r'Z_\d+' + suffix, column))

    rows = [
        (asset, {'Z_PK': 1, 'ZADDITIONALATTRIBUTES': 1, 'ZDATECREATED': 100, 'ZVISIBILITYSTATE': 0, 'ZHIDDEN': 0}),
        (asset, {'Z_PK': 2, 'ZADDITIONALATTRIBUTES': 1, 'ZDATECREATED': 200, 'ZVISIBILITYSTATE': 0, 'ZHIDDEN': 1}),
        (attributes, {'Z_PK': 1}),
        ('ZGENERICALBUM', {'Z_PK': 7, 'Z_ENT': ALBUM_ENTITY, 'ZKIND': 2, 'ZPARENTFOLDER': 8, 'ZCREATIONDATE': 300,
                           'ZPENDINGITEMSCOUNT': 11, 'ZCACHEDPHOTOSCOUNT': 12, 'ZCACHEDVIDEOSCOUNT': 13,
                           'ZCACHEDCOUNT': 14, 'ZTRASHEDSTATE': 1, 'ZTRASHEDDATE': 400, 'ZCLOUDDELETESTATE': 1}),
        ('ZGENERICALBUM', {'Z_PK': 8, 'ZKIND': 3999, 'ZCREATIONDATE': 500, 'ZPENDINGITEMSCOUNT': 15,
                           'ZTRASHEDSTATE': 0, 'ZTRASHEDDATE': 600, 'ZCLOUDDELETESTATE': 0}),
        (join, {link(join, 'ASSETS'): 1, link(join, 'ALBUMS'): 7}),
        (join, {link(join, 'ASSETS'): 2, link(join, 'ALBUMS'): 7}),
        (lists, {link(lists, 'ALBUMS'): 7}),
    ]
    with closing(sqlite3.connect(path)) as db:
        for table, names in columns.items():
            db.execute(f'CREATE TABLE {table} ({", ".join(sorted(names))})')
        for table, values in rows:
            kept = {column: value for column, value in values.items() if column in columns[table]}
            db.execute(f'INSERT INTO {table} ({", ".join(kept)}) VALUES ({", ".join("?" * len(kept))})',
                       list(kept.values()))
        if primary_key:
            db.execute('CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR)')
            db.execute('INSERT INTO Z_PRIMARYKEY VALUES (?, ?)', (ALBUM_ENTITY, entity_name))
        db.commit()


def run(query_index, version, **store):
    """The artifact's rows as {header without its position number: value}, checking the position numbers."""
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'Photos.sqlite'
        write_store(path, queries()[query_index], **store)
        context = SimpleNamespace(get_files_found=lambda: [str(path)], get_report_folder=lambda: directory)
        with patch.object(parser.iOS, 'get_version', return_value=version):
            headers, rows, _ = getattr(parser, NAME).__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    assert [int(name.rsplit('-', 1)[1]) for name in names] == list(range(len(names)))
    assert all(len(row) == len(names) for row in rows)
    return [dict(zip((name.rsplit('-', 1)[0] for name in names), row)) for row in rows]


class TestPh022AlbumAssets(unittest.TestCase):

    def test_ios_13_values_sit_under_their_own_headers(self):
        row = run(2, '13.3.1')[0]
        expected = {
            'zGenAlbum-Creation Date': '2001-01-01 00:05:00',
            'ParentzGenAlbum-Creation Date': '2001-01-01 00:08:20',
            'ParentzGenAlbum-Pending Items Count': 15,
            'ParentzGenAlbum-Kind': '3999-Parent_Root_for_Generic_Album-3999',
            'ParentzGenAlbum-Trashed State': '0-ParentzGenAlbum Not In Trash-0',
            'ParentzGenAlbum-Trash Date': '2001-01-01 00:10:00',
            'ParentzGenAlbum-Cloud Delete State': '0-ParentzGenAlbum Cloud Not Deleted-0',
            'zGenAlbum-Pending Items Count': 11,
            'zGenAlbum- Cached Photos Count': 12,
            'zGenAlbum- Cached Videos Count': 13,
            'zGenAlbum- Cached Count': 14,
            'zGenAlbum-Album Kind': '2-Non-Shared-Album-2',
            'zGenAlbum-Trashed State': 'zGenAlbum Album In Trash-1',
            'zGenAlbum-Trash Date': '2001-01-01 00:06:40',
            'zGenAlbum-Cloud Delete State': 'zGenAlbum Cloud Album Deleted-1',
        }
        self.assertEqual({header: row.get(header) for header in expected}, expected)

    def test_hidden_state_and_entity_name_in_every_version(self):
        self.assertEqual(len(queries()), len(VERSIONS))
        for index, version in enumerate(VERSIONS):
            with self.subTest(version=version):
                rows = run(index, version)
                self.assertEqual([row['zAsset-Hidden'] for row in rows],
                                 ['0-Asset Not Hidden-0', '1-Asset Hidden-1'])
                self.assertEqual({row['zAsset-Visibility State'] for row in rows}, {'0-Visible-PL-CameraRoll-0'})
                self.assertEqual({row['zGenAlbum-zENT- Entity'] for row in rows}, {'41-Album'})
                self.assertEqual({row['zGenAlbum-Album Kind'] for row in rows}, {'2-Non-Shared-Album-2'})

    def test_entity_without_a_name_is_the_stored_number(self):
        for store in ({'entity_name': None}, {'primary_key': False}):
            with self.subTest(store=store):
                rows = run(7, '18.3.2', **store)
                self.assertEqual([row['zGenAlbum-zENT- Entity'] for row in rows], [ALBUM_ENTITY] * 2)

    def test_unreadable_entity_table_keeps_the_rows(self):
        read = parser.get_sqlite_db_records

        def damaged(path, query):
            if 'Z_PRIMARYKEY' in query:
                raise sqlite3.DatabaseError('database disk image is malformed')
            return read(path, query)
        with patch.object(parser, 'get_sqlite_db_records', side_effect=damaged):
            rows = run(7, '18.3.2')
        self.assertEqual([row['zGenAlbum-zENT- Entity'] for row in rows], [ALBUM_ENTITY] * 2)


if __name__ == '__main__':
    unittest.main()
