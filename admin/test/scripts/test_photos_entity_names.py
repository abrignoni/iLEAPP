"""Entity names, cloud dates, suggestions and optimized assets of the Ph modules (synthetic stores)."""
import importlib
import re
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts.Ph126iOS26REFforAssetAnalysis import renumber_photos_entities

# module, function, one iOS version for each of its queries
ALBUMS = (
    ('Ph021AlbumsNonSharedNAD', 'Ph021NonSharedAlbumRecordswithNADPhDaPsql',
     ('11.4', '12.4', '13.3.1', '14.3', '15.0.2', '16.5', '17.6.1', '18.3.2', '26.2.1')),
    ('Ph024AssetsInSharedAlbums', 'Ph024AssetinSharedAlbumsInvitesPhDaPsql',
     ('11.4', '12.4', '13.3.1', '14.3', '15.0.2', '16.5', '17.6.1', '18.3.2', '26.2.1')),
)
SHARES = (
    ('Ph031iCloudSharePhotoLibraryNAD', 'Ph031iCloudSPLwithParticipantswithNADPhDaPsql',
     ('14.3', '16.5', '17.6.1', '18.3.2', '26.2.1')),
    ('Ph032AssetsIniCldSPLwContrib', 'Ph032iCloudSPLAssetswithContributorPhDaPsql', ('16.5', '17.6.1')),
)
ANALYSIS = (
    ('Ph094Ios14REFforAssetAnalysis', 'Ph094_1iOS14RefforAssetAnalysisPhDaPsql', ('14.3',)),
    ('Ph094Ios14REFforAssetAnalysis', 'Ph094_2iOS14RefforAssetAnalysisSyndPL', ('14.3',)),
    ('Ph095iOS15REFforAssetAnalysis', 'Ph095_1iOS15RefforAssetAnalysisPhDaPsql', ('15.3.1',)),
    ('Ph095iOS15REFforAssetAnalysis', 'Ph095_2iOS15RefforAssetAnalysisSyndPL', ('15.3.1',)),
    ('Ph096iOS16REFforAssetAnalysis', 'Ph096_1iOS16RefforAssetAnalysisPhDaPsql', ('16.5',)),
    ('Ph096iOS16REFforAssetAnalysis', 'Ph096_2iOS16RefforAssetAnalysisSyndPL', ('16.5',)),
    ('Ph097iOS17REFforAssetAnalysis', 'Ph097_1iOS17RefforAssetAnalysisPhDaPsql', ('17.3', '17.6.1')),
    ('Ph097iOS17REFforAssetAnalysis', 'Ph097_2iOS17RefforAssetAnalysisSyndPL', ('17.3', '17.6.1')),
    ('Ph098iOS18REFforAssetAnalysis', 'Ph098_1iOS18RefforAssetAnalysisPhDaPsql', ('18.3.2',)),
    ('Ph098iOS18REFforAssetAnalysis', 'Ph098_2iOS18RefforAssetAnalysisSyndPL', ('18.3.2',)),
    ('Ph098iOS18REFforAssetAnalysis', 'Ph098_3iOS18RefforAssetAnalysisGenPlayPsql', ('18.3.2',)),
    ('Ph126iOS26REFforAssetAnalysis', 'Ph126_1iOS26RefforAssetAnalysisPhDaPsql', ('26.5.2',)),
    ('Ph126iOS26REFforAssetAnalysis', 'Ph126_2iOS26RefforAssetAnalysisSyndPL', ('26.5.2',)),
    ('Ph126iOS26REFforAssetAnalysis', 'Ph126_3iOS26RefforAssetAnalysisGenPlayPsql', ('26.5.2',)),
)
CLOUD_DATES = ('zCldRes-Date Created', 'zCldRes-Last OnDemand Download Date', 'zCldRes-Last Prefetch Date', 'zCldRes-Prunedat',
               'zUserFeedback-Last Modified Date', 'zAssetAnalyState-Sort Token')
# The names are compared with the store's own table, so none of the old fixed labels can match.
NAMES = {30: 'Album', 55: 'MomentShare', 56: 'LibraryScope'}
VALUES = {'ZGENERICALBUM': {'Z_ENT': 30}, 'ZSHARE': {'Z_ENT': 55, 'ZSCOPETYPE': 4}}
CLOUD_COLUMNS = {('ZCLOUDRESOURCE', 'ZDATECREATED'), ('ZCLOUDRESOURCE', 'ZLASTONDEMANDDOWNLOADDATE'),
                 ('ZCLOUDRESOURCE', 'ZLASTPREFETCHDATE'), ('ZCLOUDRESOURCE', 'ZPRUNEDAT'),
                 ('ZUSERFEEDBACK', 'ZLASTMODIFIEDDATE'), ('ZASSETANALYSISSTATE', 'ZSORTTOKEN')}
UTC_2001_PLUS_1 = '2001-01-01 00:00:01'     # a stored 1, in seconds since 2001-01-01


def call(module, function, ios, path):
    context = SimpleNamespace(get_files_found=lambda: [str(path)], get_report_folder=lambda: str(path.parent),
                              get_relative_path=lambda found: Path(found).name)
    with patch.object(module.iOS, 'get_version', return_value=ios), patch('scripts.ilapfuncs.logfunc'):
        return getattr(module, function).__wrapped__(context)


def write_names(path, names):
    with closing(sqlite3.connect(path)) as db:
        db.execute('CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR)')
        db.executemany('INSERT INTO Z_PRIMARYKEY VALUES (?, ?)', names.items())
        db.commit()


def run(module, function, ios, names=None, album_kind=2, change=lambda query: query, drop=(), zero=()):
    """(headers, rows) for a store with one row in every table the query reads, each value 1 unless
    VALUES says otherwise or the column is in zero, which stores 0. names is what Z_PRIMARYKEY holds, {} for a store without that table."""
    module = importlib.import_module(f'scripts.artifacts.{module}')
    names = NAMES if names is None else names
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'Photos.sqlite'
        path.touch()
        if names:
            write_names(path, names)
        with patch.object(module, 'null_absent_columns', return_value='SELECT 1 WHERE 0') as seen:
            call(module, function, ios, path)
        query = change(seen.call_args[0][1])
        tables = {alias: table for table, alias in re.findall(r'(?:FROM|JOIN) (Z\w+) (z\w+|\w+z\w+)', query)}
        columns = {}
        for alias, column in re.findall(r'\b(\w+)\.(Z\w+)', query):
            if column not in drop:
                columns.setdefault(tables[alias], set()).add(column)
        with closing(sqlite3.connect(path)) as db:
            for table, found in columns.items():
                values = {column: 56 if re.fullmatch(r'Z\d+_SHARE', column) else 1 for column in found}
                values.update((column, 0) for column in found if (table, column) in zero)
                values.update((column, value) for column, value in VALUES.get(table, {}).items() if column in found)
                if 'ZKIND' in found and table == 'ZGENERICALBUM':
                    values['ZKIND'] = album_kind
                if table == 'ZINTERNALRESOURCE' and function.startswith('Ph051'):
                    values['ZLOCALAVAILABILITY'] = -1
                db.execute(f'CREATE TABLE {table} ({", ".join(values)})')
                db.execute(f'INSERT INTO {table} VALUES ({", ".join("?" * len(values))})', list(values.values()))
            db.commit()
        headers, rows, _ = call(module, function, ios, path)
    return headers, rows


def by_name(headers, row):
    """{header without its position number: value} of one row."""
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return dict(zip((re.sub(r'-\d+$', '', name) for name in names), row))


def entities(headers, rows):
    """The values of the album, share and participant entity columns that show a name. Ph094 to Ph126
    also have a zShare-zENT column with the number as stored; it is left out."""
    row = by_name(headers, rows[0])
    share = r'(SPL)?zShare-zENT-(CMM|SPL)' if 'zShare-zENT-CMM' in row else 'zShare-zENT'
    return ({value for name, value in row.items() if name.startswith('zGenAlbum-zENT- Entity')},
            {value for name, value in row.items() if re.fullmatch(share, name)},
            {value for name, value in row.items() if re.match(r'(SPL)?zSharePartic-z\d+SHARE', name)})


class TestPhotosEntityNames(unittest.TestCase):

    def test_every_query_names_the_entity_from_its_own_store(self):
        for cases, album, share in ((ALBUMS, True, False), (SHARES, False, True), (ANALYSIS, True, True)):
            for module, function, versions in cases:
                for ios in versions:
                    with self.subTest(function=function, ios=ios):
                        kind = 1505 if function.startswith('Ph024') else 2
                        headers, rows = run(module, function, ios, album_kind=kind)
                        self.assertEqual(len(rows), 1)
                        albums, shares, participants = entities(headers, rows)
                        self.assertEqual(albums, {'30-Album'} if album else set())
                        self.assertLessEqual(shares, {'55-MomentShare'})
                        self.assertLessEqual(participants, {'56-LibraryScope'})
                        self.assertEqual(bool(shares or participants), share)

    def test_a_store_without_the_table_or_the_name_shows_the_number(self):
        for names in ({}, {30: None}, {1: 'Asset'}):
            for module, function, ios in (('Ph021AlbumsNonSharedNAD', ALBUMS[0][1], '18.3.2'),
                                          ('Ph031iCloudSharePhotoLibraryNAD', SHARES[0][1], '18.3.2'),
                                          ('Ph098iOS18REFforAssetAnalysis', ANALYSIS[8][1], '18.3.2')):
                with self.subTest(names=names, function=function):
                    # a column the store lacks must still be reported empty beside the bare numbers
                    headers, rows = run(module, function, ios, names=names, drop=('ZCLOUDDELETESTATE', 'Z61_SHARE'))
                    self.assertEqual(len(rows), 1)
                    albums, shares, participants = entities(headers, rows)
                    self.assertLessEqual(albums, {30})
                    self.assertLessEqual(shares, {55})
                    self.assertLessEqual(participants, {None})
                    self.assertTrue(albums or shares)

    def test_an_unreadable_table_costs_the_names_and_not_the_rows(self):
        module = importlib.import_module('scripts.artifacts.Ph126iOS26REFforAssetAnalysis')
        query = "SELECT a.Z_ENT || (SELECT Z_NAME FROM Z_PRIMARYKEY WHERE Z_ENT = a.Z_ENT) FROM ZSHARE a"
        with patch.object(module, 'get_sqlite_db_records', side_effect=sqlite3.DatabaseError('malformed')), \
                patch.object(module, 'logfunc') as log:
            self.assertEqual(module.name_photos_entities('Photos.sqlite', query),
                             'SELECT a.Z_ENT || NULL FROM ZSHARE a')
        self.assertEqual(log.call_count, 2)

    def test_ios_27_reads_the_renumbered_share_column_and_names_it(self):
        numbers = {2: 'AlbumList', 3: 'Asset', 33: 'GenericAlbum', 34: 'Album', 59: 'Memory', 67: 'Share',
                   76: 'Suggestion', **NAMES}
        numbers[30] = 'Unrelated'       # Album is 34 in this store
        for module, function in (('Ph126iOS26REFforAssetAnalysis', ANALYSIS[11][1]),
                                 ('Ph031iCloudSharePhotoLibraryNAD', SHARES[0][1])):
            with self.subTest(function=function):
                queries = []
                headers, rows = run(module, function, '27.2', names=numbers,
                                    change=lambda query, seen=queries: seen.append(query) or query)
                self.assertNotIn('Z66_SHARE', queries[0])
                self.assertIn('WHERE Z_ENT = zSharePartic.Z67_SHARE', queries[0])
                self.assertEqual(entities(headers, rows)[1:], ({'55-MomentShare'}, {'56-LibraryScope'}))

    def test_renumbering_leaves_the_name_lookup_alone(self):
        lookup = '(SELECT Z_NAME FROM Z_PRIMARYKEY WHERE Z_ENT = zGenAlbum.Z_ENT)'
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'Photos.sqlite'
            write_names(path, {34: 'Album'})
            self.assertEqual(renumber_photos_entities(str(path), lookup, '27.2'), lookup)


class TestPhotosAnalysisColumns(unittest.TestCase):

    def test_cloud_dates_are_converted_and_typed(self):
        for module, function, versions in ANALYSIS:
            for ios in versions:
                with self.subTest(function=function, ios=ios):
                    headers, rows = run(module, function, ios)
                    row = by_name(headers, rows[0])
                    typed = {re.sub(r'-\d+$', '', header[0]) for header in headers if isinstance(header, tuple)}
                    dates = [name for name in CLOUD_DATES if name in row]
                    self.assertGreaterEqual(len(dates), 5)
                    self.assertEqual([row[name] for name in dates], [UTC_2001_PLUS_1] * len(dates))
                    self.assertLessEqual(set(dates), typed)
                    headers, rows = run(module, function, ios, zero=CLOUD_COLUMNS)
                    row = by_name(headers, rows[0])
                    self.assertEqual([row[name] for name in dates], [None] * len(dates))

    def test_ios_14_shows_the_stored_value_that_has_no_label(self):
        labels = {('ZASSET', 'ZCOMPLETE'): ('zAsset Complete', '1-Yes-1'), ('ZASSET', 'ZKIND'): ('zAsset-Kind', '1-Video-1'),
                  ('ZASSET', 'ZFAVORITE'): ('zAsset-Favorite', '1-Asset Favorite-1'),
                  ('ZMEMORY', 'ZFAVORITE'): ('zMemory-Favorite Memory', 'Memory Favorite-1'),
                  ('ZADDITIONALASSETATTRIBUTES', 'ZORIGINALORIENTATION'):
                      ('zAddAssetAttr-Original Orientation', '1-Video-Default-Adjustment-Horizontal-Camera-(left)-1')}
        for stored, accuracy, shown in ((77, 65.5, 65.5), (None, None, None), (1, -1.0, '-1.0')):
            values = {**VALUES, 'ZMOMENT': {'ZGPSHORIZONTALACCURACY': accuracy}}
            for table, column in labels:
                values.setdefault(table, {})[column] = stored
            for module, function, versions in ANALYSIS[:2]:
                with self.subTest(function=function, stored=stored), patch.dict(VALUES, values):
                    headers, rows = run(module, function, versions[0])
                    row = by_name(headers, rows[0])
                    self.assertEqual({name: row[name] for name, _ in labels.values()},
                                     {name: {1: label, None: None, 77: 'Unknown-New-Value!: 77'}[stored]
                                      for name, label in labels.values()})
                    self.assertEqual(row['zMoment-GPS Horizontal Accuracy'], shown)

    def test_burst_rows_show_the_stored_trashed_state(self):
        cases = {0: '0-Asset Not In Trash-Recently Deleted-0', 1: '1-Asset In Trash-Recently Deleted-1',
                 7: 'Unknown-New-Value!: 7', None: None, 'absent': None}
        for function, versions in (('Ph009_1BurstAvalanchePhDaPsql', ('13.3.1', '16.5', '18.3.2')),
                                   ('Ph009_3BurstAvalancheGenPlayPsql', ('18.3.2',))):
            for ios in versions:
                for stored, shown in cases.items():
                    table = 'ZGENERICASSET' if ios.startswith('13') else 'ZASSET'
                    drop = ('ZTRASHEDSTATE',) if stored == 'absent' else ()
                    values = {table: {'ZTRASHEDSTATE': stored, 'ZDIRECTORY': 'folder'}}
                    with self.subTest(function=function, ios=ios, stored=stored), patch.dict(VALUES, values):
                        headers, rows = run('Ph009BurstAvalanche', function, ios, names={}, drop=drop)
                        self.assertEqual([len(row) for row in rows], [len(headers)])
                        row = by_name(headers, rows[0])
                        self.assertEqual(row['zAsset-Trashed State-RecentlyDeleted'], shown)
                        self.assertEqual(row['zAsset-Directory-Path'], 'folder')

    def test_ios_17_suggestions_are_read_through_the_stored_entity_number(self):
        for ios, entity in (('17.0', 58), ('17.5.1', 58), ('17.6.1', 59)):
            for function in (ANALYSIS[6][1], ANALYSIS[7][1]):
                with self.subTest(ios=ios, function=function):
                    headers, rows = run('Ph097iOS17REFforAssetAnalysis', function, ios, change=lambda query, entity=entity:
                                        re.sub(r'\.Z_\d+(SUGGESTIONSBEING)', rf'.Z_{entity}\1', query))
                    row = by_name(headers, rows[0])
                    self.assertEqual([row['SBKAzSugg-zPK'], row['SBRAzSugg-zPK']], [1, 1])


class TestPhotosOptimizedAssets(unittest.TestCase):

    def test_a_store_without_the_duplicate_detector_column_keeps_its_rows(self):
        for ios in ('16.1.1', '17.0', '18.0', '26.0'):
            with self.subTest(ios=ios):
                headers, rows = run('Ph051PossOptimizedAssetsIntResouData', 'Ph051PossibleOptimizedAssetsIntResouPhDaPsql',
                                    ios, drop=('ZDUPLICATEDETECTORPERCEPTUALPROCESSINGSTATE',))
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0][0], UTC_2001_PLUS_1)
                self.assertEqual({value for name, value in by_name(headers, rows[0]).items()
                                  if 'Duplicate Detector Perceptual Processing State' in name}, {None})


class TestPhotosCloudDownloadRequests(unittest.TestCase):

    def test_the_request_count_is_not_typed_as_a_date(self):
        for number in (1, 2):
            function = {1: 'Ph002_1AssetBasicGenAlbumDataPhDaPsql', 2: 'Ph002_2AssetBasicConversationDataSyndPL'}[number]
            for ios in ('14.3', '15.0.2', '16.5', '17.0', '18.3.2', '26.5.2'):
                with self.subTest(function=function, ios=ios):
                    headers, rows = run('Ph002BasicAssetandAlbumData', function, ios)
                    self.assertEqual(by_name(headers, rows[0])['zAsset-Cloud Download Requests'], 1)
                    self.assertIn('zAsset-Cloud Download Requests',
                                  [re.sub(r'-\d+$', '', header) for header in headers if isinstance(header, str)])


class TestPhotosOriginalOrientation(unittest.TestCase):

    def test_a_stored_value_with_no_label_shows_its_own_number(self):
        main = ('14.3', '15.3.1', '16.5', '17.6.1', '18.3.2', '26.5.2')
        checks = ANALYSIS[2:] + (
            ('Ph050AssetIntResouData', 'Ph050_1AssetIntResouPhDaPsql', main),
            ('Ph050AssetIntResouData', 'Ph050_2AssetIntResouSyndPL', main),
            ('Ph050AssetIntResouData', 'Ph050_3AssetIntResouGenPlayPsql', main[4:]),
            ('Ph051PossOptimizedAssetsIntResouData', 'Ph051PossibleOptimizedAssetsIntResouPhDaPsql', main))
        for module, function, versions in checks:
            for ios in versions:
                with self.subTest(function=function, ios=ios):
                    # Every other column holds 1, ZASSET.ZORIENTATION included.
                    headers, rows = run(module, function, ios, zero={('ZADDITIONALASSETATTRIBUTES', 'ZORIGINALORIENTATION')})
                    self.assertEqual(by_name(headers, rows[0])['zAddAssetAttr-Original Orientation'], 'Unknown-New-Value!: 0')


if __name__ == '__main__':
    unittest.main()
