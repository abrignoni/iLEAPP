"""Text that holds half of an emoji keeps its row, and reads the same in every output.

Python reads the JSON escape '\\ud83c' on its own as a lone surrogate, which neither SQLite nor a
UTF-8 file takes. It is shown as that escape. Every value here is made up.
"""
import contextlib
import csv
import datetime
import hashlib
import html
import io
import json
import pathlib
import re
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import ilapfuncs, lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import artifact_processor, OutputParameters  # pylint: disable=wrong-import-position
from scripts.utf16_halves import HALVES, join_halves, storable  # pylint: disable=wrong-import-position

HIGH, LOW, EMOJI = '\ud83c', '\udfa7', '\U0001f3a7'
STAMP = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=datetime.timezone.utc)
HEADERS = (('Timestamp', 'datetime'), 'Text', 'Latitude', 'Longitude')
# The text as a module hands it over, and as every output has to show it.
TEXTS = (
    ('plain', 'plain'),
    (json.loads('"cut \\ud83c"'), r'cut \ud83c'),
    (f'é {EMOJI} <b>', f'é {EMOJI} <b>'),
    (f'two halves {HIGH}{LOW}', f'two halves {EMOJI}'),
    (f'{LOW} wrong way {LOW}{HIGH}', r'\udfa7 wrong way \udfa7\ud83c'),
    (r'written out \ud83c', r'written out \ud83c'),
    ('last', 'last'),
)
SHOWN = [shown for _text, shown in TEXTS]
ROWS = [(STAMP, text, 1.5, 2.5) for text, _shown in TEXTS]

__artifacts_v2__ = {
    name: {'name': name, 'description': '', 'author': '', 'creation_date': '', 'last_update_date': '',
           'category': 'Unit', 'notes': '', 'output_types': 'all', 'artifact_icon': 'file'}
    for name in ('half_list', 'half_stream', 'half_async', 'half_media')}


@artifact_processor
def half_list(_context):
    """Returns a list."""
    return HEADERS, list(ROWS), 'a.json'


@artifact_processor
def half_stream(context):
    """Writes its rows while it runs."""
    result = context.create_artifact_result(headers=HEADERS, source_path='a.json')
    result.extend(ROWS)
    return result


@artifact_processor
def half_async(context):
    """Hands over an iterable, which a second thread writes."""
    return context.create_artifact_result(headers=HEADERS, source_path='a.json', rows=iter(ROWS), async_write=True)


@artifact_processor
def half_media(_context):
    """Names a media file with half an emoji, and puts another into a media column."""
    reference = ilapfuncs.check_in_embedded_media('a.json', b'\x89PNG\r\n\x1a\n', f'photo {HIGH}')
    return ('Text', ('Photo', 'media')), [('one', reference), ('two', f'not a reference {HIGH}')], 'a.json'


class Helpers(unittest.TestCase):
    """What is changed and what is not."""

    def test_only_text_with_a_half_changes(self):
        for text, shown in TEXTS:
            self.assertEqual((storable(text), join_halves(text)), (shown, shown))
        for value in (None, 5, 1.5, True, b'\xed\xa0\xbc', [HIGH], '', 'a\x00b', f'é{EMOJI}', '\uffff\ufeff'):
            self.assertIs(storable(value), value)

    def test_a_file_gets_the_same_text(self):
        for text, shown in TEXTS:
            self.assertEqual(text.encode('utf-8', HALVES), shown.encode('utf-8'))
        with self.assertRaises(UnicodeDecodeError):
            b'\xff'.decode('utf-8', HALVES)


class Outputs(unittest.TestCase):
    """The rows of an artifact in every output."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        for name in ('screen_output_file_path', 'screen_output_file_path_devinfo',
                     'screen_output_file_path_lava_only'):
            self.addCleanup(setattr, OutputParameters, name, getattr(OutputParameters, name, ''))
        self.out = OutputParameters(folder.name, 'r')
        self.base = pathlib.Path(self.out.output_folder_base)
        self.reports = self.base / '_HTML' / 'Unit'
        self.reports.mkdir()
        Context.set_output_params(self.out)
        lavafuncs.initialize_lava('in', str(self.base), 'fs')
        self.addCleanup(self.close)

    def close(self):
        """Leave no run behind for the next test."""
        ilapfuncs.close_screen_log()
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = lavafuncs.lava_data = lavafuncs.lava_db_path = None
        Context.clear()

    def run_artifact(self, artifact):
        """Run it as the main script does, which hands over a time zone in iLEAPP only."""
        given = (['a.json'], str(self.reports), SimpleNamespace(file_infos={}), False, 'UTC')
        with contextlib.redirect_stdout(io.StringIO()):
            artifact(*given[:artifact.__code__.co_argcount])

    def read(self, folder, name, query):
        """All rows of a query on one of the SQLite outputs."""
        db = sqlite3.connect(self.base / folder / name)
        try:
            return db.execute(query).fetchall()
        finally:
            db.close()

    def test_every_output_shows_the_same_text_for_every_row(self):
        for artifact in (half_list, half_stream, half_async):
            name = artifact.__name__
            with self.subTest(name):
                self.run_artifact(artifact)
                lava = lavafuncs.lava_db.execute(f'SELECT text FROM {name} ORDER BY rowid').fetchall()
                self.assertEqual([row[0] for row in lava], SHOWN)
                self.assertEqual([entry['record_count'] for entry in lavafuncs.lava_data['artifacts']['Unit']
                                  if entry['name'] == name], [len(ROWS)])

                page = (self.reports / f'{name}.temphtml').read_text(encoding='utf-8')
                cells = re.findall(r'<td>(.*?)</td>', page)
                self.assertEqual([html.unescape(cell) for cell in cells[1::4]], SHOWN)

                with open(self.base / '_TSV Exports' / f'{name}.tsv', encoding='utf-8-sig', newline='') as handle:
                    self.assertEqual([row[1] for row in csv.reader(handle, delimiter='\t')], ['Text'] + SHOWN)

                timeline = self.read('_Timeline', 'tl.db', f"SELECT datalist FROM data WHERE activity = '{name}'")
                self.assertEqual([json.loads(row[0])['Text'] for row in timeline], SHOWN)

    def test_a_half_in_any_batch_loses_and_repeats_no_row(self):
        rows = [(str(number), f'{number} {HIGH}' if number % 7 == 5 else str(number)) for number in range(50)]
        expected = [(first, second.replace(HIGH, r'\ud83c')) for first, second in rows]
        for number, options in enumerate(({'batch_size': 50}, {'batch_size': 3}, {'batch_size': 1},
                                          {'batch_size': 4, 'async_write': True})):
            with self.subTest(options):
                table, _map, types = lavafuncs.lava_create_sqlite_table(f'batches{number}', ('A', 'B'))
                count = lavafuncs.lava_insert_sqlite_data(table, rows, types, ('A', 'B'), None, **options)
                stored = lavafuncs.lava_db.execute(f'SELECT a, b FROM {table} ORDER BY rowid').fetchall()
                self.assertEqual((count, stored), (50, expected))

    def test_other_values_are_stored_as_before_beside_a_half(self):
        headers = ('A', 'B', 'C', 'D', ('E', 'number'), ('F', 'datetime'))
        row = (None, b'\xed\xa0\xbc', ['x', EMOJI], 1.25, 7, STAMP)
        table, _map, types = lavafuncs.lava_create_sqlite_table('others', headers)
        for rows in ([row], [(HIGH,) + row[1:], row]):
            lavafuncs.lava_insert_sqlite_data(table, rows, types, headers, None)
        plain, half, beside = lavafuncs.lava_db.execute(f'SELECT * FROM {table} ORDER BY rowid').fetchall()
        self.assertEqual(plain, (None, b'\xed\xa0\xbc', json.dumps(['x', EMOJI]), '1.25', 7, STAMP.timestamp()))
        self.assertEqual((beside, half), (plain, (r'\ud83c',) + plain[1:]))

    def test_first_column_of_the_timeline_and_the_points_of_the_map(self):
        headers = ('Timestamp', 'Latitude', 'Longitude')
        rows = [(f'today {HIGH}', '1.5', '2.5'), (f'today {HIGH}{LOW}', '3.5', '4.5')]
        ilapfuncs.timeline(str(self.reports), 'places', rows, headers)
        ilapfuncs.kmlgen(str(self.reports), 'places', rows, headers)
        shown = [(r'today \ud83c',), (f'today {EMOJI}',)]
        self.assertEqual(self.read('_Timeline', 'tl.db', 'SELECT key FROM data'), shown)
        self.assertEqual(self.read('_KML Exports', '_latlong.db', 'SELECT timestamp FROM data'), shown)
        kml = (self.base / '_KML Exports' / 'places.kml').read_text(encoding='utf-8')
        self.assertEqual(re.findall('<name>(.*?)</name>', kml), [row[0] for row in shown])

    def test_media_names_and_values_that_are_no_reference(self):
        self.run_artifact(half_media)
        stored = lavafuncs.lava_db.execute('SELECT * FROM half_media ORDER BY rowid').fetchall()
        names = lavafuncs.lava_db.execute('SELECT id, name FROM _lava_media_references').fetchall()
        self.assertEqual([tuple(row) for row in names], [(stored[0][1], r'photo \ud83c')])
        self.assertEqual([tuple(row) for row in stored], [('one', stored[0][1]), ('two', None)])

    def test_a_name_with_a_raw_byte_and_the_same_byte_spelled_out_stay_two_files(self):
        raw, spelled, words = 'a\udcff.png', r'a\udcff.png', f'é{EMOJI}.png'
        infos, folder = {}, self.base / 'staged'
        folder.mkdir()
        for number, source in enumerate((raw, spelled, words)):
            staged = folder / f'{number}.png'
            staged.write_bytes(b'\x89PNG\r\n\x1a\n' + bytes([number]))
            infos[str(staged)] = SimpleNamespace(source_path=source, creation_date=0, modification_date=0)
        Context.set_seeker(SimpleNamespace(file_infos=infos))
        Context.set_artifact_info({'name': 'A'})
        Context.set_artifact_name('A')
        Context.set_module_name('m')
        Context.set_module_file_path('m.py')
        Context.set_files_found(list(infos))
        references = [ilapfuncs.check_in_media(staged, 'same name') for staged in infos]
        items = [tuple(row) for row in lavafuncs.lava_db.execute(
            'SELECT id, source_path, extraction_path FROM _lava_media_items ORDER BY rowid')]
        self.assertEqual((len(set(references)), len({row[0] for row in items})), (3, 3))
        self.assertEqual([row[1] for row in items], [spelled, spelled, words])
        self.assertEqual([(self.base / row[2]).read_bytes()[-1] for row in items], [0, 1, 2])
        self.assertEqual(items[2][0], hashlib.sha1(words.encode()).hexdigest())

    def test_two_names_of_one_file_stay_two_references(self):
        Context.set_artifact_info({'name': 'A'})
        Context.set_artifact_name('A')
        Context.set_module_name('m')
        Context.set_module_file_path('m.py')
        Context.set_files_found(['a.json'])
        Context.set_seeker(SimpleNamespace(file_infos={}))
        names = (f'photo {HIGH}', r'photo \ud83c', f'é{EMOJI}')
        data = b'\x89PNG\r\n\x1a\n'
        references = [ilapfuncs.check_in_embedded_media('a.json', data, name) for name in names]
        stored = [tuple(row) for row in lavafuncs.lava_db.execute(
            'SELECT id, name FROM _lava_media_references ORDER BY rowid')]
        self.assertEqual(stored, list(zip(references, (names[1], names[1], names[2]))))
        self.assertEqual(len(set(references)), 3)
        media_id = hashlib.sha1(data).hexdigest()
        self.assertEqual(references[2], hashlib.sha1(f'{media_id}-A-{names[2]}'.encode()).hexdigest())

    def test_file_paths_and_the_manifest(self):
        lavafuncs.lava_insert_sqlite_artifact_search_pattern(1, 'm', 'a', f'*/{HIGH}')
        lavafuncs.lava_insert_sqlite_file_path(1, f'folder/{HIGH}')
        self.assertEqual(tuple(lavafuncs.lava_db.execute(
            'SELECT regex, file_path FROM _artifact_search_patterns, _file_path_list').fetchone()),
            (r'*/\ud83c', r'folder/\ud83c'))
        Context.set_artifact_info({'name': 'A'})
        Context.set_module_file_path('m.py')
        lavafuncs.lava_process_artifact('Unit', 'm', 'A', (f'Text {HIGH}',), source_path=f'folder/{HIGH}')
        entry = lavafuncs.lava_data['artifacts']['Unit'][0]
        self.assertEqual((entry['source_path'], entry['column_map']), (r'folder/\ud83c', {'text_': r'Text \ud83c'}))

    def test_run_log(self):
        with contextlib.redirect_stdout(io.TextIOWrapper(io.BytesIO(), encoding='utf-8')):
            ilapfuncs.logfunc(f'name {HIGH}')
            ilapfuncs.logfunc(ValueError(f'name {HIGH}{LOW}'))
        ilapfuncs.close_screen_log()
        log = pathlib.Path(OutputParameters.screen_output_file_path).read_text(encoding='utf-8')
        self.assertEqual(log.split('<br>\n')[:2], [r'name \ud83c', f'name {EMOJI}'])

    @unittest.skipUnless(hasattr(ilapfuncs, 'identifiers'), 'this LEAPP writes no device information')
    def test_device_info(self):
        # pylint: disable=no-member
        with mock.patch.dict(ilapfuncs.identifiers, {'Unit': {'Name': {
                'value': f'phone {HIGH}', 'source_file': 'a.plist', 'artifact': 'a'}}}, clear=True):
            ilapfuncs.write_device_info()
        info = pathlib.Path(OutputParameters.screen_output_file_path_devinfo).read_text(encoding='utf-8')
        self.assertIn(r'phone \ud83c', info)

    @unittest.skipUnless(hasattr(ilapfuncs, 'usergen'), 'this LEAPP writes no such databases')
    def test_user_names_and_ip_addresses(self):
        # pylint: disable=no-member
        rows = [(f'name {HIGH}', 'app', 'artifact', 'page', f'data {HIGH}{LOW}'), ('name', None, 'artifact', 5, '')]
        shown = [(r'name \ud83c', 'app', 'artifact', 'page', f'data {EMOJI}'), ('name', None, 'artifact', '5', '')]
        for write, folder, name in ((ilapfuncs.usergen, '_Usernames DB', '_usernames.db'),
                                    (ilapfuncs.ipgen, '_IPAddress DB', '_ipaddresses.db')):
            write(str(self.reports), rows)
            self.assertEqual(self.read(folder, name, 'SELECT * FROM data'), shown)


if __name__ == '__main__':
    unittest.main()
