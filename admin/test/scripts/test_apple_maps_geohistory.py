"""get_appleMapsSearchHistory on synthetic GeoHistory.mapsdata records (every value invented for the
test): the placeRequest payload is read from a list item of field 8 and of field 7 records.
"""
import base64
import pathlib
import plistlib
import tempfile
import unittest
from datetime import datetime
from types import SimpleNamespace

from scripts import blackboxprotobuf
from scripts.artifacts import appleMapsSearchHistory as module

BYTES = {'type': 'bytes', 'name': ''}
DOUBLE = {'type': 'double', 'name': ''}


def message(fields):
    return {'type': 'message', 'message_typedef': fields, 'name': ''}


REQUEST = {'1': message({'1': BYTES}),
           '8': message({'1': message({
               '3': BYTES,
               '4': message({'1': message({'5': DOUBLE, '6': DOUBLE, '7': DOUBLE, '8': DOUBLE})}),
               '7': message({'12': message({'1': BYTES}), '10000': BYTES})})})}
# The filler text keeps the decoder from reading a list item as anything but a message.
ITEM_PLACE = message({'1': message({'10': message({'3': BYTES})})})
ENTRY = message({'1': message({'4': message({'8': ITEM_PLACE, '11': message({'2': BYTES})})})})


def request(app, text=None):
    fields = {'1': {'1': app}}
    if text:
        fields['8'] = {'1': {'3': text, '4': {'1': {'5': 1.5, '6': 2.5, '7': 3.5, '8': 4.5}},
                             '7': {'12': {'1': text}, '10000': text}}}
    return b'placeRequest=' + base64.b64encode(bytes(blackboxprotobuf.encode_message(fields, REQUEST)))


def entry(place, stored_request):
    return {'1': {'4': [{'8': {'1': {'10': {'3': place}}}}, {'11': {'2': stored_request}}]}}


class GeoHistoryTests(unittest.TestCase):

    def run_records(self, *contents, sort_keys=False):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'GeoHistory.mapsdata'
            path.write_bytes(plistlib.dumps({'MSPHistory': {'records': {
                f'GUID-{i}': {'modificationDate': datetime(2020, 1, 1, 0, 0, i), 'contents': bytes(content)}
                for i, content in enumerate(contents)}}}, sort_keys=sort_keys))
            headers, rows, _ = module.get_appleMapsSearchHistory.__wrapped__(SimpleNamespace(
                get_files_found=lambda: [str(path)], get_relative_path=lambda p: p))
        names = [h if isinstance(h, str) else h[0] for h in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_field_8_record_shows_its_search_terms_and_place(self):
        content = blackboxprotobuf.encode_message(
            {'8': {'2': entry(b'Invented Place!', request(b'com.example.maps', b'invented text'))}},
            {'8': message({'2': ENTRY})})
        row, = self.run_records(content)
        self.assertEqual((row['App'], row['Search Term 1'], row['Search Term 2']),
                         ('com.example.maps', 'invented text', 'invented text'))
        self.assertEqual((row['Lat1'], row['Lon1'], row['Lat2'], row['Lon2']), (1.5, 2.5, 3.5, 4.5))
        self.assertEqual(row['Place Text'], 'Invented Place!')

    def test_field_7_record_shows_the_app_of_a_short_list(self):
        content = blackboxprotobuf.encode_message(
            {'7': {'1': {'1': [{'2': entry(b'First Place!', request(b'com.example.maps'))},
                               {'2': entry(b'Second Place!', b'other=')}]}}},
            {'7': message({'1': message({'1': message({'2': ENTRY})})})})
        row, = self.run_records(content)
        self.assertEqual(row['App'], 'com.example.maps')
        self.assertEqual(row['Place Text'], 'First Place!')
        self.assertEqual(row['Search Term 1'], '')

    def field_8(self, stored_request):
        return blackboxprotobuf.encode_message({'8': {'2': entry(b'Invented Place!', stored_request)}},
                                               {'8': message({'2': ENTRY})})

    def test_a_missing_field_does_not_hide_the_others(self):
        fields = {'1': {'1': b'com.example.maps'}, '8': {'1': {'7': {'10000': b'invented text'}}}}
        payload = base64.b64encode(bytes(blackboxprotobuf.encode_message(fields, REQUEST)))
        row, = self.run_records(self.field_8(b'placeRequest=' + payload))
        self.assertEqual((row['App'], row['Search Term 1'], row['Search Term 2'], row['Lat1']),
                         ('com.example.maps', '', 'invented text', ''))

    def test_a_damaged_request_costs_only_its_own_values(self):
        good = self.field_8(request(b'com.example.maps', b'invented text'))
        truncated = b'placeRequest=' + base64.b64encode(b'\x42\x0a\x0a\x08\x22\x06\x0a\x04\x29\x00\x00\x00')
        for damaged in (b'placeRequest', b'placeRequest=A', truncated):
            rows = self.run_records(good, self.field_8(damaged), good)
            self.assertEqual([row['Search Term 1'] for row in rows], ['invented text', '', 'invented text'])

    def test_a_damaged_record_does_not_stop_the_others(self):
        good = self.field_8(request(b'com.example.maps', b'invented text'))
        for damaged in (b'\x08\x80', b'\x0f\x01', b'\x0a\x05ab'):
            with self.subTest(damaged=damaged):
                rows = self.run_records(good, damaged, good)
                self.assertEqual([row['Record GUID'] for row in rows if row['App']], ['GUID-0', 'GUID-2'])

    def test_a_record_of_another_shape_does_not_stop_the_others(self):
        good = self.field_8(request(b'com.example.maps', b'invented text'))
        single = blackboxprotobuf.encode_message(
            {'7': {'1': {'1': {'2': entry(b'Only Place!', b'other=')}}}},
            {'7': message({'1': message({'1': message({'2': ENTRY})})})})
        for other in (b'\x38\x01', b'\x30\x01', b'\x40\x01', single):
            with self.subTest(other=other):
                rows = self.run_records(good, other, good)
                self.assertEqual([row['Record GUID'] for row in rows], ['GUID-0', 'GUID-1', 'GUID-2'])

    def test_a_request_without_base64_padding_is_read(self):
        for text in (b'invented', b'invented t', b'invented te', b'invented tex'):
            row, = self.run_records(self.field_8(request(b'com.example.maps', text).rstrip(b'=')))
            self.assertEqual((row['App'], row['Search Term 1']), ('com.example.maps', text.decode()))

    def test_two_entries_are_not_mixed(self):
        point = {'1': {'1': b'com.example.maps'}, '8': {'4': {'4': {'1': {'1': 0.0, '2': 0.0}}}}}
        typedef = {'1': message({'1': BYTES}),
                   '8': message({'4': message({'4': message({'1': message({'1': DOUBLE, '2': DOUBLE})})})})}

        def stored(latitude, longitude):
            point['8']['4']['4']['1'] = {'1': latitude, '2': longitude}
            return b'placeRequest=' + base64.b64encode(bytes(blackboxprotobuf.encode_message(point, typedef)))

        content = blackboxprotobuf.encode_message(
            {'7': {'1': {'1': [{'2': entry(b'First Place!', stored(1.5, 2.5))},
                               {'2': entry(b'Second Place!', stored(3.5, 4.5))}]}}},
            {'7': message({'1': message({'1': message({'2': ENTRY})})})})
        row, = self.run_records(content)
        self.assertEqual((row['Place Text'], row['Latitude'], row['Longitude']), ('First Place!', 1.5, 2.5))

    def test_the_date_does_not_depend_on_the_key_order(self):
        content = blackboxprotobuf.encode_message({'6': {'1': b'one', '2': b'two'}}, {'6': message({'1': BYTES, '2': BYTES})})
        for sort_keys in (True, False):
            rows = self.run_records(content, content, sort_keys=sort_keys)
            self.assertEqual([row['Timestamp'].second for row in rows], [0, 1])


if __name__ == '__main__':
    unittest.main()
