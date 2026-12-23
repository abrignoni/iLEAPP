"""Keyboard lexicon strings, app usage dates and typing records, on synthetic files.

Every string, application and value here is made up for the test.
"""
import os
import plistlib
import sqlite3
import struct
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import keyboard  # pylint: disable=wrong-import-position

HEADER = b'DynamicDictionary-9\x00\x00\x00\x02'
COUNT = b'\xc0\x01\x1a\x01\x00\x00\x00\x00\x00\x00\x00'


def column_names(headers):
    return [header[0] if isinstance(header, tuple) else header for header in headers]


def lexicon_file(version, *records):
    """A dynamic-lexicon.dat: each record is the bytes before the date, the date and the word."""
    body = b''.join(numbers + struct.pack('>f', seconds) + word.encode() + b'\x00'
                    for numbers, seconds, word in records)
    return (b'DynamicDictionary-' + version + b'\x00' + struct.pack('>I', len(records)) + body
            + b'\x56\xa0\x5c\x84')


# A number of seconds the 4-byte float holds exactly
SECONDS = 600000000.0
DATED = b'\xc0\xc0\x00\x01'  # word number 0xC00001


class KeyboardDatedWordsTest(unittest.TestCase):
    def run_on(self, artifact, *contents):
        with tempfile.TemporaryDirectory() as folder:
            paths = []
            for number, content in enumerate(contents):
                keyboard_folder = os.path.join(folder, 'mobile', 'Library', 'Keyboard',
                                               f'k{number}-dynamic.lm')
                os.makedirs(keyboard_folder)
                paths.append(os.path.join(keyboard_folder, 'dynamic-lexicon.dat'))
                with open(paths[-1], 'wb') as file:
                    file.write(content)
            with mock.patch.object(keyboard, 'logfunc') as log:
                _, rows, source = artifact.__wrapped__(SimpleNamespace(
                    get_files_found=lambda: paths, get_relative_path=os.path.basename))
        self.assertEqual(source.split('\n') if artifact is keyboard.keyboardDatedWords else paths, paths)
        return rows, [call.args[0] for call in log.call_args_list]

    def test_dated_words_of_both_layouts(self):
        when = datetime(2001, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=SECONDS)
        nine = lexicon_file(b'9',
                       (b'\x05\x01\x00\x00\x00', 0, 'apple'),              # 1-byte word number
                       (b'\x84\x33\x80\x9b\x0e\x00\x00', 0, 'pear'),       # 2-byte number and count
                       (DATED + b'\x01\x00\x00\x01', SECONDS, 'plumm'))
        eight = lexicon_file(b'8', (DATED + b'\x01\x00\xd0\x00\x00\x00', SECONDS, 'fig'))
        rows, logged = self.run_on(keyboard.keyboardDatedWords, nine, eight)
        self.assertEqual(rows, [(when, 'plumm', 'k0-dynamic.lm'), (when, 'fig', 'k1-dynamic.lm')])
        self.assertEqual(logged, [])
        rows, logged = self.run_on(keyboard.keyboardLexicon, nine)
        self.assertEqual(rows[0][0], 'apple,pear,plumm')
        self.assertEqual(logged, [])

    def test_a_file_that_cannot_be_read_is_named_and_the_others_are_kept(self):
        good = lexicon_file(b'9', (DATED + b'\x01\x00\x00\x01', SECONDS, 'plumm'))
        cut_word = good[:good.index(b'plumm') + 3]
        cut_number = good[:good.index(DATED) + 2]
        for bad in (cut_word, cut_number, b'', good.replace(b'-9', b'-7'), good.replace(b'plumm', b'\xffluma'),
                    lexicon_file(b'9', (DATED + b'\x01\x00\x00\x01', float('inf'), 'plumm')),
                    lexicon_file(b'9', (DATED + b'\x01\x00\x00\x01', float('nan'), 'plumm'))):
            with self.subTest(bad=bad):
                rows, logged = self.run_on(keyboard.keyboardDatedWords, bad, good)
                self.assertEqual([row[1:] for row in rows], [('plumm', 'k1-dynamic.lm')])
                self.assertEqual(len(logged), 1)
                self.assertIn('dynamic-lexicon.dat', logged[0])

    def test_the_word_list_falls_back_to_a_text_search(self):
        rows, logged = self.run_on(keyboard.keyboardLexicon, b'DynamicDictionary-7\x00\x00apple\x00')
        self.assertEqual(rows[0][0], 'apple')
        self.assertEqual(len(logged), 1)


class KeyboardLexiconTest(unittest.TestCase):
    def strings(self, content):
        with tempfile.TemporaryDirectory() as folder:
            lexicon = os.path.join(folder, 'mobile', 'Library', 'Keyboard', 'en-dynamic.lm')
            os.makedirs(lexicon)
            path = os.path.join(lexicon, 'dynamic-lexicon.dat')
            with open(path, 'wb') as file:
                file.write(content)
            _, rows, _ = keyboard.keyboardLexicon.__wrapped__(  # pylint: disable=no-member
                SimpleNamespace(get_files_found=lambda: [path], get_relative_path=os.path.basename))
        self.assertEqual(len(rows), 1)
        return rows[0][0].split(',') if rows[0][0] else []

    def test_a_byte_that_is_not_text_ends_the_string(self):
        # 'N(' and a byte that is not UTF-8 stand before the word
        self.assertEqual(self.strings(HEADER + b'\x01N(\xae\x85apple\x00'), ['apple'])

    def test_letters_outside_ascii_stay_in_the_word(self):
        words = ['caf\u00e9s', '\u00e9l\u00e8ve', 'l\u2019\u00e9t\u00e9', "l'\u00e9t\u00e9",
                 'No\u00ebl', "N'\u00e9tait", '\u0441\u043b\u043e\u0432\u043e']
        content = HEADER + b''.join(COUNT + word.encode() + b'\x00' for word in words)
        self.assertEqual(self.strings(content), words)

    def test_bytes_before_a_word_that_decode_as_a_letter_are_not_reported(self):
        # 4E 28 C4 95: the last two bytes decode as the letter U+0115
        self.assertEqual(self.strings(HEADER + b'\x01N(\xc4\x95apple\x00'), ['apple'])

    def test_fragment_that_no_zero_byte_ends_is_not_reported(self):
        self.assertEqual(self.strings(HEADER + b'\x01N3t\x0bapple\x00\x01N3t\xf0pear\x00'),
                         ['apple', 'pear'])

    def test_string_at_the_end_of_the_file(self):
        self.assertEqual(self.strings(HEADER + COUNT + b'apple\x00' + COUNT + b'pear'),
                         ['apple', 'pear'])

    def test_file_header_of_any_version_is_left_out(self):
        self.assertEqual(self.strings(b'DynamicDictionary-8\x00\x00' + COUNT + b'apple\x00'),
                         ['apple'])


class KeyboardAppUsageTest(unittest.TestCase):
    def test_start_date_is_a_calendar_date(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'app_usage_database.plist')
            with open(path, 'wb') as file:
                plistlib.dump({'app.synthetic': [
                    {'startDate': datetime(2020, 1, 2), 'appTime': 1.5,
                     'keyboardTimes': [0.5, 0.25]}]}, file)
            headers, rows, _ = keyboard.keyboardAppUsage.__wrapped__(  # pylint: disable=no-member
                SimpleNamespace(get_files_found=lambda: [path]))
        self.assertEqual(headers[:2],
                         (('startDate (date part)', 'date'), 'Application (as stored)'))
        self.assertEqual(rows, [('2020-01-02', 'app.synthetic', 1.5, '0.5, 0.25')])


class KeyboardTypingRecordsTest(unittest.TestCase):
    def run_artifact(self, records, table='usermodeltransientrecords'):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'user_model_database.sqlite')
            db = sqlite3.connect(path)
            db.execute(f'''CREATE TABLE {table} (ROWID INTEGER PRIMARY KEY AUTOINCREMENT,
                key TEXT NOT NULL, input_mode TEXT NOT NULL, value INTEGER DEFAULT 0,
                secondary_value INTEGER DEFAULT 0, real_value REAL DEFAULT 0,
                properties BLOB, last_update_date REAL DEFAULT 0, journaled)''')
            db.executemany(f'''INSERT INTO {table} (key, input_mode, value, secondary_value,
                real_value, properties, last_update_date) VALUES (?, ?, ?, ?, ?, ?, ?)''', records)
            db.commit()
            db.close()
            headers, rows, source = keyboard.keyboardTypingRecords.__wrapped__(  # pylint: disable=no-member
                SimpleNamespace(get_files_found=lambda: [path + '-wal', path]))
            self.assertEqual(source, path)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return column_names(headers), rows

    @staticmethod
    def properties(**values):
        keys = list(values)
        return plistlib.dumps({
            '$version': 100000, '$archiver': 'NSKeyedArchiver',
            '$top': {'root': plistlib.UID(1)},
            '$objects': ['$null',
                         {'$class': plistlib.UID(2),
                          **{key: plistlib.UID(3 + at) for at, key in enumerate(keys)}},
                         {'$classname': 'Synthetic', '$classes': ['Synthetic', 'NSObject']},
                         *values.values()]}, fmt=plistlib.PlistFormat.FMT_BINARY)

    def test_rows_in_time_order_with_the_keyboard_fields(self):
        headers, rows = self.run_artifact([
            ('key.later', 'fr_FR', 7, 2, 0.0,
             self.properties(secondaryLanguage='en', secondaryRegion='GB', layoutName='AZERTY'),
             1600000001.75),
            ('key.first', 'en_US', 3, 0, 3.0, self.properties(layoutName='QWERTY'),
             1600000000.25)])
        self.assertEqual(headers[0], 'Last Update Date')
        self.assertEqual(rows, [
            (datetime(2020, 9, 13, 12, 26, 40, tzinfo=timezone.utc), 'key.first',
             3, 0, 3.0, 'en_US', None, None, 'QWERTY'),
            (datetime(2020, 9, 13, 12, 26, 41, tzinfo=timezone.utc), 'key.later',
             7, 2, 0.0, 'fr_FR', 'en', 'GB', 'AZERTY')])

    def test_record_with_unreadable_properties_is_kept(self):
        _, rows = self.run_artifact([
            ('key.damaged', 'en_US', 1, 0, 0.0, b'bplist00damaged', 1600000000.0),
            ('key.none', 'en_US', 2, 0, 0.0, None, 1600000001.0),
            ('key.good', 'en_US', 3, 0, 0.0, self.properties(layoutName='QWERTY'),
             1600000002.0)])
        self.assertEqual([(row[1], row[-1]) for row in rows],
                         [('key.damaged', None), ('key.none', None), ('key.good', 'QWERTY')])

    def test_store_without_the_table(self):
        _, rows = self.run_artifact([], table='other')
        self.assertEqual(rows, [])


if __name__ == '__main__':
    unittest.main()
