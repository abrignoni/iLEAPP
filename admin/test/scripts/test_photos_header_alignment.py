"""Every Photos.sqlite column a Ph module selects must land under the header that names it."""
import ast
import difflib
import re
import unittest
from pathlib import Path

ARTIFACTS = Path(__file__).resolve().parents[3] / 'scripts' / 'artifacts'

# Ph036 builds its SQL from the columns each store has, so it holds no fixed list to compare.
QUERY_BUILT_AT_RUN_TIME = {'Ph036iCloudCollectionSharesNAD'}


def selected_columns(query):
    """The (SQL expression, alias) of every column in the outer SELECT list, in order."""
    query = re.sub(r'--[^\n]*', '', query)
    begin = re.search(r'\bSELECT\b', query, re.I).end()
    depth, columns = 0, []
    for token in re.compile(r"'(?:[^']|'')*'|\w+|[(),]").finditer(query, begin):
        text = token.group().upper()
        depth += (text == '(') - (text == ')')
        if depth == 0 and text in (',', 'FROM'):
            column = query[begin:token.start()].strip()
            alias = re.search(r"\bAS\s+'([^']+)'$", column, re.I)
            columns.append((column[:alias.start()].strip(), alias.group(1)) if alias
                           else (column, column))
            begin = token.end()
            if text == 'FROM':
                break
    return columns


def row_indices(row, count):
    """The selected column behind each output cell. row is None when rows pass through as read."""
    if row is None:
        return list(range(count))
    cells, used = [], set()
    for cell in row.elts:
        source = ast.unparse(cell)
        read = re.findall(r'\brow\[(\d+)\]', source)
        if source == '*row[:-1]':
            cells += range(count - 1)
        elif len(read) == 1:                # row[n], or a call that decodes row[n]
            cells.append(int(read[0]))
        elif isinstance(cell, ast.Name):    # a decoded copy of a column, placed below
            cells.append(None)
        elif isinstance(cell, ast.Starred) and 'row[-1]' in source:
            used.add(count - 1)             # its headers are added where the rows are returned
        else:
            raise AssertionError(f'cell not understood: {source}')
    used.update(cell for cell in cells if cell is not None)
    unused = [index for index in range(count) if index not in used]
    return [unused.pop(0) if cell is None and unused else cell for cell in cells] + \
        [None] * len(unused)                # a selected column that is never reported


def branches(source):
    """(iOS range, selected columns, output cells, headers) of every fixed query in a module."""
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.If):
            continue
        found = {}
        for item in (item for statement in node.body for item in ast.walk(statement)):
            if isinstance(item, ast.Assign) and isinstance(item.targets[0], ast.Name):
                name, value = item.targets[0].id, item.value
                if name == 'query' and isinstance(value, ast.Constant) \
                        or name == 'data_headers' and isinstance(value, ast.Tuple):
                    found[name] = value
            elif isinstance(item, ast.Call) and ast.unparse(item.func) == 'data_list.append':
                found['row'] = item.args[0]
        if 'query' in found:
            columns = selected_columns(found['query'].value)
            headers = [(header.elts[0].value, header.elts[1].value)
                       if isinstance(header, ast.Tuple) else (header.value, None)
                       for header in found['data_headers'].elts]
            yield (' to '.join(re.findall(r"parse\('([\d.]+)'\)", ast.unparse(node.test))),
                   columns, row_indices(found.get('row'), len(columns)), headers)


def plain(name):
    """A name without its trailing position number, case, spaces or punctuation."""
    return re.sub(r'[^a-z0-9]', '', re.sub(r'-\d+$', '', name).lower())


def likeness(first, second):
    """How alike two plain names are, from 0 to 1."""
    return difflib.SequenceMatcher(None, first, second, autojunk=False).ratio()


def misplaced(columns, cells, headers):
    """Headers that name another selected column better than the one whose value they show."""
    problems = []
    if len(cells) != len(headers) or None in cells:
        problems.append(f'{len(columns)} columns, {len(cells)} cells, {len(headers)} headers')
    names = [plain(alias) for _, alias in columns]
    for position, (cell, (header, _)) in enumerate(zip(cells, headers)):
        if cell is None or plain(header) == names[cell]:
            continue
        own = likeness(plain(header), names[cell])
        others = {name for (sql, _), name in zip(columns, names)
                  if sql != columns[cell][0] and name != names[cell]}
        shortened = names[cell].startswith(plain(header)) and plain(header) not in others
        if not shortened and any(likeness(plain(header), name) >= own for name in others):
            problems.append(f'{position}: {header!r} is over {columns[cell][1]!r}')
    return problems


def wrong_share_numbers(columns, cells, headers):
    """zNNSHARE headers over a column that is not ZNN_SHARE."""
    problems = []
    for cell, (header, _) in zip(cells, headers):
        named = re.search(r'z(\d+)SHARE', header)
        read = set() if cell is None else set(re.findall(r'\bZ(\d+)_SHARE\b', columns[cell][0]))
        if named and read != {named.group(1)}:
            problems.append(f'{header!r} is over {sorted(read)}')
    return problems


def wrong_date_types(columns, cells, headers):
    """Headers typed as a date over something else, or not typed over a date."""
    return [f'{header!r} is typed {kind}' for cell, (header, kind) in zip(cells, headers)
            if (kind == 'datetime') != ('DATETIME(' in columns[cell][0].upper())]


EXAMPLE = '''
if version.parse(iosversion) >= version.parse('13'):
    query = """SELECT a.ZONE AS 'zAsset-Focal Lenght', CASE a.ZTWO WHEN 1 THEN 'x, FROM y' END
        AS 'zAsset-Focal Lenth in 35MM', a.ZTHREE AS 'zAsset-Kind', MAX(a.Z4, 0) AS 'zAsset-Count'
        FROM ZASSET a"""
    for row in db_records:
        data_list.append((row[0], row[1], row[2], row[3]))
    data_headers = ('zAsset-Focal Length-0', 'zAsset-Focal Length in 35MM-1', 'zAsset-Kind-2',
                    'zAsset-Count-3')
'''


class TestPhotosHeaderAlignment(unittest.TestCase):
    """Compare each query with the row tuple and the headers of the same version branch."""

    def test_each_value_is_under_its_own_header(self):
        for path in sorted(ARTIFACTS.glob('Ph*.py')):
            source = path.read_text(encoding='utf-8')
            compared = 0
            for ios, columns, cells, headers in branches(source):
                compared += 1
                with self.subTest(module=path.stem, ios=ios, branch=compared):
                    self.assertEqual(misplaced(columns, cells, headers), [])
            if path.stem not in QUERY_BUILT_AT_RUN_TIME:
                with self.subTest(module=path.stem):
                    self.assertEqual(compared, len(re.findall(r'^ +query = f?[\'"]', source, re.M)),
                                     'a query was not compared')

    def test_date_types_cover_only_dates(self):
        for path in sorted(ARTIFACTS.glob('Ph*.py')):
            for ios, columns, cells, headers in branches(path.read_text(encoding='utf-8')):
                with self.subTest(module=path.stem, ios=ios):
                    self.assertEqual(wrong_date_types(columns, cells, headers), [])

    def test_share_headers_carry_the_number_of_the_column_they_read(self):
        compared = 0
        for path in sorted(ARTIFACTS.glob('Ph*.py')):
            for ios, columns, cells, headers in branches(path.read_text(encoding='utf-8')):
                compared += sum('SHARE' in header for header, _ in headers)
                with self.subTest(module=path.stem, ios=ios):
                    self.assertEqual(wrong_share_numbers(columns, cells, headers), [])
        self.assertGreater(compared, 0)

    def test_imported_by_headers_have_one_spelling_in_every_branch(self):
        album = 'SWYConverszGenAlbum-Imported by Bundle Identifier'
        for stem, expected in (('Ph025SWYConvAlbumsNAD', {album}),
                               ('Ph026SyndicationPLAssets', {album, 'zAddAssetAttr-Imported by Bundle Identifier',
                                                             'zAddAssetAttr-Imported by Display Name'})):
            found = [{re.sub(r'-\d+$', '', header) for header, _ in headers if 'imported' in header.lower()}
                     for *_, headers in branches((ARTIFACTS / f'{stem}.py').read_text(encoding='utf-8'))]
            with self.subTest(module=stem):
                self.assertEqual(found, [expected] * 10)

    def test_ios_14_analysis_headers_name_the_column_they_read(self):
        expected = {
            'zAsset-Analysis State Modification Date-163': 'zAsset.ZANALYSISSTATEMODIFICATIONDATE',
            'zGenAlbum-Cloud Last Contribution Date-352': 'zGenAlbum.ZCLOUDLASTCONTRIBUTIONDATE',
            'zAsset-Face Area Points-392': 'zAsset.ZFACEAREAPOINTS',
            'zDetFace-Hidden-438': 'zDetFace.ZHIDDEN',
            'CMzCldMastMedData-zPK= zCldMast-MediaMetaData Key-1147': 'CMzCldMastMedData.Z_PK',
            'AAAzCldMastMedData-zPK= zAddAssetAttr-MediaMetaData-1151': 'AAAzCldMastMedData.Z_PK',
            'zMedAnlyAstAttr-zPK= zAsset-Media Analysis Attributes Key-1233': 'zMedAnlyAstAttr.Z_PK',
            'z26Asset-FOK-3Assets-1269': 'z26Assets.Z_FOK_3ASSETS',
            'zAsset-SortToken-1': 'zAsset.ZSORTTOKEN',
            'zDetFace-In Trash-439': 'zDetFace.ZISINTRASH',
            'zCldRes-Uniform Type Identifier-1081': 'zCldRes.ZUNIFORMTYPEIDENTIFIER',
            'zCldSharedCommentLiked-Is Like-237': 'zCldSharedCommentLiked.ZISLIKE',
            'zCldSharedCommentLiked-Liked Asset Key= zAsset-zPK-1175': 'zCldSharedCommentLiked.ZLIKEDASSET',
            'zCldSharedCommentLiked-CldFeedLikeCommentEntry Key-1176':
                'zCldSharedCommentLiked.ZCLOUDFEEDLIKECOMMENTENTRY',
            'zCldSharedCommentLiked-FOK-Cld-Feed-Like-Comment-Entry-Key-1177':
                'zCldSharedCommentLiked.Z_FOK_CLOUDFEEDLIKECOMMENTENTRY',
            'zExtAttr-Focal Length-16': 'zExtAttr.ZFOCALLENGTH',
            'zShare-Should Ignore Budgets-CMM-285': 'zShare.ZSHOULDIGNOREBUDGETS',
            'SPLzShare-Should Ignore Budgets-SPL-286': 'SPLzShare.ZSHOULDIGNOREBUDGETS',
            'zSharePartic-Permission-295': 'zSharePartic.ZPERMISSION',
            'SPLzSharePartic-Permission-296': 'SPLzSharePartic.ZPERMISSION',
            'zDetFace-Cluster Sequence Number-431': 'zDetFace.ZCLUSTERSEQUENCENUMBER',
            'zDetFace-Cluster Sequence Number-445': 'zDetFace.ZCLUSTERSEQUENCENUMBER',
            'zFaceCrop-Invalid Merge Candidate Person UUID-4TableStart-463':
                'zFaceCrop.ZINVALIDMERGECANDIDATEPERSONUUID',
            'zFaceCrop-Invalid Merge Candidate Person UUID-1211': 'zFaceCrop.ZINVALIDMERGECANDIDATEPERSONUUID',
            'zMemory-AssetListPredicate-495': 'zMemory.ZASSETLISTPREDICATE',
            'SBKAzSugg-Cached Photos Count-990': 'SBKAzSugg.ZCACHEDPHOTOSCOUNT',
            'SBRAzSugg-Cached Photos Count-1013': 'SBRAzSugg.ZCACHEDPHOTOSCOUNT',
            'zAssetAnalyState-Analysis State-1034': 'zAssetAnalyState.ZANALYSISSTATE',
            'zCompAssetAttr-Interesting Subject Score-1046': 'zCompAssetAttr.ZINTERESTINGSUBJECTSCORE',
            'zCompAssetAttr-Tastefully Blurred Score-1060': 'zCompAssetAttr.ZTASTEFULLYBLURREDSCORE',
            'zCompAssetAttr-Well Timed Shot Score-1063': 'zCompAssetAttr.ZWELLTIMEDSHOTSCORE',
            'zAsset-Highlight Being Summary Assets-HBSA Key-1113': 'zAsset.ZHIGHLIGHTBEINGSUMMARYASSETS'}
        source = (ARTIFACTS / 'Ph094Ios14REFforAssetAnalysis.py').read_text(encoding='utf-8')
        # the "= key" part of a header is the join that fills the column
        for join in ('CMzCldMastMedData.Z_PK = zCldMast.ZMEDIAMETADATA', 'AAAzCldMastMedData.Z_PK = zAddAssetAttr.ZMEDIAMETADATA',
                     'zAsset.ZMEDIAANALYSISATTRIBUTES = zMedAnlyAstAttr.Z_PK',
                     'zAsset.Z_PK = zCldSharedCommentLiked.ZLIKEDASSET'):
            self.assertEqual(source.count(f' ON {join}\n'), 2)
        found = list(branches(source))
        self.assertEqual(len(found), 2)
        for ios, columns, cells, headers in found:
            with self.subTest(ios=ios):
                read = {header: columns[cell][0] for cell, (header, _) in zip(cells, headers)}
                self.assertEqual([header for header, column in expected.items()
                                  if column not in re.findall(r'\w+\.\w+', read.get(header, ''))], [])
                self.assertEqual([alias for _, alias in columns],
                                 [re.sub(r'-\d+$', '', header) for header, _ in headers])
                self.assertEqual(len(headers), len({header for header, _ in headers}))

    def test_a_column_has_the_same_name_in_every_module(self):
        names = {
            'zAsset.ZSORTTOKEN': 'zAsset-SortToken',
            'zAsset.ZANALYSISSTATEMODIFICATIONDATE': 'zAsset-Analysis State Modification Date',
            'zAsset.ZFACEAREAPOINTS': 'zAsset-Face Area Points',
            'zAsset.ZHIGHLIGHTBEINGSUMMARYASSETS': 'zAsset-Highlight Being Summary Assets',
            'zExtAttr.ZFOCALLENGTH': 'zExtAttr-Focal Length',
            'zGenAlbum.ZCLOUDLASTCONTRIBUTIONDATE': 'zGenAlbum-Cloud Last Contribution Date',
            'SWYConverszGenAlbum.ZCLOUDLASTCONTRIBUTIONDATE': 'SWYConverszGenAlbum-Cloud Last Contribution Date',
            'zDetFace.ZHIDDEN': 'zDetFace-Hidden',
            'zDetFace.ZISINTRASH': 'zDetFace-In Trash',
            'zDetFace.ZCLUSTERSEQUENCENUMBER': 'zDetFace-Cluster Sequence Number',
            'zFaceCrop.ZINVALIDMERGECANDIDATEPERSONUUID': 'zFaceCrop-Invalid Merge Candidate Person UUID',
            'zCldRes.ZUNIFORMTYPEIDENTIFIER': 'zCldRes-Uniform Type Identifier',
            'zCldSharedCommentLiked.ZISLIKE': 'zCldSharedCommentLiked-Is Like',
            'zCldSharedCommentLiked.ZLIKEDASSET': 'zCldSharedCommentLiked-Liked Asset Key= zAsset-zPK',
            'zCldSharedCommentLiked.ZCLOUDFEEDLIKECOMMENTENTRY':
                'zCldSharedCommentLiked-CldFeedLikeCommentEntry Key',
            'zCldSharedCommentLiked.Z_FOK_CLOUDFEEDLIKECOMMENTENTRY':
                'zCldSharedCommentLiked-FOK-Cld-Feed-Like-Comment-Entry-Key',
            'CMzCldMastMedData.Z_PK': 'CMzCldMastMedData-zPK= zCldMast-MediaMetaData Key',
            'AAAzCldMastMedData.Z_PK': 'AAAzCldMastMedData-zPK= zAddAssetAttr-MediaMetaData',
            'zMedAnlyAstAttr.Z_PK': 'zMedAnlyAstAttr-zPK= zAsset-Media Analysis Attributes Key'}
        joins = {'CMzCldMastMedData.Z_PK': 'zCldMast.ZMEDIAMETADATA',
                 'AAAzCldMastMedData.Z_PK': 'zAddAssetAttr.ZMEDIAMETADATA',
                 'zMedAnlyAstAttr.Z_PK': 'zAsset.ZMEDIAANALYSISATTRIBUTES',
                 'zCldSharedCommentLiked.ZLIKEDASSET': 'zAsset.Z_PK'}
        misspelt = re.compile('Lenght|Lenth|Audion |Assest|Fingetprint|Infered|'
                              'Ignor |Premission|Squence|Canidate|Predicte|Cahed|Analyisis|Intersting|'
                              'Tastfully|Timeed|Highligh |Modificaion|Alternat |Assset|Orginating|Orignial|'
                              'Recogition|zDetFace-In Trash.Recently|zDetFace-Hidden.Asset|Sequence Number Key|FOK-3Assets=|'
                              "z3MemoryBCAs-[^'\n]*Custom User")
        seen, problems = set(), []
        for path in sorted([*ARTIFACTS.glob('Ph*.py'), ARTIFACTS / 'photosMetadata.py']):
            source = path.read_text(encoding='utf-8')
            problems += [f'{path.stem}: {word}' for word in set(misspelt.findall(source))]
            if path.stem == 'photosMetadata':
                continue
            for key in joins:
                table = key.split('.')[0]
                problems += [f'{path.stem}: {left} = {right}' for left, right in
                             re.findall(rf'JOIN \w+ {table} ON ([\w.]+) = ([\w.]+)', source)
                             if key in joins and {left, right} != {key, joins[key]}]
            if path.stem in QUERY_BUILT_AT_RUN_TIME:
                continue
            for ios, columns, cells, headers in branches(source):
                for cell, (header, _) in zip(cells, headers):
                    for column in set(re.findall(r'\w+\.\w+', columns[cell][0])) & set(names):
                        seen.add(column)
                        if not header.startswith(names[column]):
                            problems.append(f'{path.stem} {ios}: {header!r} is over {column}')
        self.assertEqual(problems, [])
        self.assertEqual(seen, set(names))

    def test_share_titles_name_the_kind_of_share_the_query_selects(self):
        # Ph030 lists every share, Ph031 Shared Photo Libraries, Ph034 iCloud link shares,
        # Ph035 iCloud link assets and the share each one points to
        expected = {'Ph030iCloudShareMethodsNAD': 'zShare-Title', 'Ph031iCloudSharePhotoLibraryNAD': 'zShare-Title-SPL',
                    'Ph034iCloudSharedLinksNAD': 'zShare-Title-CMM', 'Ph035iCloudSharedLinkAssets': 'zShare-Title-CMM'}
        for module, title in expected.items():
            for ios, columns, cells, headers in branches((ARTIFACTS / f'{module}.py').read_text(encoding='utf-8')):
                with self.subTest(module=module, ios=ios):
                    self.assertEqual([re.sub(r'-\d+$', '', header) for cell, (header, _) in zip(cells, headers)
                                      if columns[cell][0] == 'zShare.ZTITLE'], [title])

    def test_spelling_passes_but_a_swap_or_a_shift_does_not(self):
        def problems(old='', new=''):
            self.assertIn(old, EXAMPLE)
            (_, *branch), = branches(EXAMPLE.replace(old, new, 1))
            return misplaced(*branch)

        self.assertEqual(problems(), [])
        self.assertTrue(problems("Length-0', 'zAsset-Focal Length in 35MM-1'",
                                 "Length in 35MM-0', 'zAsset-Focal Length-1'"), 'headers swapped')
        self.assertTrue(problems('row[1], row[2]', 'row[2], row[1]'), 'cells swapped')
        self.assertTrue(problems("'zAsset-Focal Length in 35MM-1', ", ''), 'header left out')
        self.assertTrue(problems(', row[3]', ''), 'column not reported')

    def test_shared_photo_library_columns_read_the_shared_photo_library_tables(self):
        seen, problems = set(), []
        for path in sorted(ARTIFACTS.glob('Ph*.py')):
            if path.stem in QUERY_BUILT_AT_RUN_TIME:
                continue
            for ios, columns, _, _ in branches(path.read_text(encoding='utf-8')):
                both = any('SPLzShare.' in sql for sql, _ in columns)
                for sql, alias in columns:
                    table = re.match(r'SPLz\w+(?=-)', alias)
                    if both and re.match(r'zShare-.*-SPL( |$)', alias):
                        problems.append(f'{path.stem} {ios}: {alias!r} is named for the other share')
                    if table:
                        seen.add(table.group())
                        read = set(re.findall(r'(\w+)\.\w+', re.sub(r"'[^']*'", '', sql)))
                        if read != {table.group()}:
                            problems.append(f'{path.stem} {ios}: {alias!r} reads {sorted(read)}')
        self.assertEqual(problems, [])
        self.assertEqual(seen, {'SPLzShare', 'SPLzSharePartic'})


if __name__ == '__main__':
    unittest.main()
