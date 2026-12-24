"""Line - Messages: the chat, coordinates and alternative text of each message (SYNTHETIC stores)."""
import plistlib
import sqlite3
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts import ilapfuncs, lavafuncs
from scripts.artifacts import line as module

STORE = 'PrivateStore/P_uaccount/Messages/Line.sqlite'
MESSAGE = ('Z_PK', 'ZCONTENTTYPE', 'ZTIMESTAMP', 'ZCHAT', 'ZSENDER', 'ZLATITUDE', 'ZLONGITUDE', 'ZID', 'ZTEXT',
           'ZCONTENTMETADATA')
OLD_MESSAGE = ('Z_PK', 'ZTIMESTAMP', 'ZSENDER', 'ZID', 'ZTEXT')
USERS = [(1, 'uaaa', 'Synthetic A'), (2, 'ubbb', 'Synthetic B'), (3, 'uccc', 'Synthetic A')]
CHATS = [(1, 'uaaa'), (2, 'ubbb'), (3, 'uccc'), (4, 'uaccount')]


def metadata(**fields):
    """A keyed archive of a dictionary, as ZCONTENTMETADATA stores it."""
    objects = ['$null', None, *fields, *fields.values(),
               {'$classname': 'NSDictionary', '$classes': ['NSDictionary', 'NSObject']}]
    count = len(fields)
    objects[1] = {'NS.keys': [plistlib.UID(2 + number) for number in range(count)],
                  'NS.objects': [plistlib.UID(2 + count + number) for number in range(count)],
                  '$class': plistlib.UID(len(objects) - 1)}
    return plistlib.dumps({'$version': 100000, '$archiver': 'NSKeyedArchiver', '$top': {'root': plistlib.UID(1)},
                           '$objects': objects}, fmt=plistlib.PlistFormat.FMT_BINARY)


def message(number, chat=1, sender=None, text='text', content_type=0, latitude=0.0, longitude=0.0, extra=None):
    return (number, content_type, 1700000000000 + number * 1000, chat, sender, latitude, longitude,
            f'id{number}', text, extra)


def rows_for(messages, columns=MESSAGE, chats=True):
    """The artifact's rows, as dicts by message id, for one store."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / STORE
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.execute(f'CREATE TABLE ZMESSAGE ({", ".join(columns)})')
        db.executemany(f'INSERT INTO ZMESSAGE VALUES ({", ".join("?" * len(columns))})',
                       [[row[MESSAGE.index(column)] for column in columns] for row in messages])
        db.execute('CREATE TABLE ZUSER (Z_PK, ZMID, ZNAME)')
        db.executemany('INSERT INTO ZUSER VALUES (?, ?, ?)', USERS)
        if chats:
            db.execute('CREATE TABLE ZCHAT (Z_PK, ZMID)')
            db.executemany('INSERT INTO ZCHAT VALUES (?, ?)', CHATS)
        db.commit()
        db.close()
        headers, rows, _ = module.line.__wrapped__(SimpleNamespace(get_files_found=lambda: [str(path)]))
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    found = [dict(zip(names, row, strict=True)) for row in rows]
    ids = [row['Message ID'] for row in found]
    if len(ids) != len(set(ids)):
        raise AssertionError(f'duplicate Message IDs in rows: {ids}')
    return {row['Message ID']: row for row in found}


class LineMessages(unittest.TestCase):

    def test_sent_and_received_messages_show_the_same_chat(self):
        rows = rows_for([message(1, chat=1, sender=1), message(2, chat=1), message(3, chat=2)])
        self.assertEqual([(row['Sent / Received'], row['Username'], row['Chat']) for _, row in sorted(rows.items())],
                         [('Incoming', 'Synthetic A', 'Synthetic A (uaaa)'),
                          ('Outgoing', None, 'Synthetic A (uaaa)'),
                          ('Outgoing', None, 'Synthetic B (ubbb)')])

    def test_two_people_with_one_name_stay_two_chats(self):
        rows = rows_for([message(1, chat=1, sender=1), message(2, chat=3, sender=3)])
        self.assertNotEqual(rows['id1']['Chat'], rows['id2']['Chat'])

    def test_a_chat_without_a_user_shows_its_identifier(self):
        rows = rows_for([message(1, chat=4), message(2, chat=None)])
        self.assertEqual((rows['id1']['Chat'], rows['id2']['Chat']), ('uaccount', ''))

    def test_a_second_user_row_for_one_mid_does_not_repeat_the_message(self):
        with mock.patch(f'{__name__}.USERS', USERS + [(4, 'uaaa', 'Later')]):
            rows = rows_for([message(1, chat=1), message(2, chat=1)])
        self.assertEqual([row['Chat'] for row in rows.values()], ['Synthetic A (uaaa)'] * 2)

    def test_coordinates_are_shown_only_on_location_messages(self):
        rows = rows_for([message(1, content_type=100, latitude=10.5, longitude=-20.25),
                         message(2, content_type=1, latitude=640.0, longitude=480.0),
                         message(3, content_type=100), message(4)])
        self.assertEqual([(row['Latitude'], row['Longitude']) for _, row in sorted(rows.items())],
                         [(10.5, -20.25), ('', ''), ('', ''), ('', '')])

    def test_alternative_text_is_shown_and_message_stays_as_stored(self):
        rows = rows_for([message(1, content_type=17, text=' ', extra=metadata(ALT_TEXT='Synthetic', PUBLIC='1')),
                         message(2, content_type=17, text=' ', extra=metadata(PUBLIC='1')), message(3)])
        self.assertEqual([(row['Message'], row['Alternative Text']) for _, row in sorted(rows.items())],
                         [(' ', 'Synthetic'), (' ', ''), ('text', '')])

    def test_damaged_metadata_is_logged_and_keeps_every_message(self):
        whole = metadata(ALT_TEXT='Synthetic')
        with mock.patch.object(module, 'logfunc') as log:
            rows = rows_for([message(1, content_type=17, extra=whole[:-20]), message(2, content_type=17, extra=whole)])
        self.assertEqual((rows['id1']['Alternative Text'], rows['id2']['Alternative Text']), ('', 'Synthetic'))
        self.assertEqual(log.call_count, 1)

    def test_a_store_without_the_chat_table_or_newer_columns_keeps_its_messages(self):
        for columns, chats in ((OLD_MESSAGE, True), (OLD_MESSAGE, False), (MESSAGE, False)):
            rows = rows_for([message(1, sender=2), message(2)], columns, chats)
            self.assertEqual([(row['Username'], row['Message'], row['Chat'], row['Latitude'])
                              for _, row in sorted(rows.items())],
                             [('Synthetic B', 'text', '', ''), (None, 'text', '', '')])

    def test_the_conversation_view_names_columns_of_the_report(self):
        headers, _, _ = module.line.__wrapped__(SimpleNamespace(get_files_found=lambda: []))
        names = {header[0] if isinstance(header, tuple) else header for header in headers}
        view = module.__artifacts_v2__['line']['data_views']['conversation']
        for key, value in view.items():
            if key not in lavafuncs.CONVERSATION_VALUE_KEYS:
                self.assertLessEqual({value} if isinstance(value, str) else set(value), names, key)
        self.assertEqual(view['conversationDiscriminatorColumn'], 'Chat')

    def test_kml_output_names_chat_message_and_message_id(self):
        kml_columns = module.__artifacts_v2__['line']['kml_columns']
        self.assertEqual(kml_columns, ('Chat', 'Message', 'Message ID'))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / STORE
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.execute(f'CREATE TABLE ZMESSAGE ({", ".join(MESSAGE)})')
            db.execute(f'INSERT INTO ZMESSAGE VALUES ({", ".join("?" * len(MESSAGE))})',
                       message(1, chat=1, sender=1, text='Meet here', content_type=100,
                               latitude=10.5, longitude=-20.25))
            db.execute('CREATE TABLE ZUSER (Z_PK, ZMID, ZNAME)')
            db.executemany('INSERT INTO ZUSER VALUES (?, ?, ?)', USERS)
            db.execute('CREATE TABLE ZCHAT (Z_PK, ZMID)')
            db.executemany('INSERT INTO ZCHAT VALUES (?, ?)', CHATS)
            db.commit()
            db.close()
            headers, rows, _ = module.line.__wrapped__(SimpleNamespace(get_files_found=lambda: [str(path)]))
            names = [header[0] if isinstance(header, tuple) else header for header in headers]
            report_folder = Path(folder, 'Messaging', 'Line - Messages')
            report_folder.mkdir(parents=True)
            ilapfuncs.kmlgen(str(report_folder), 'Line - Messages', rows, names, kml_columns)
            tree = ET.parse(Path(folder, '_KML Exports', 'Line - Messages.kml'))
        kml = '{http://www.opengis.net/kml/2.2}'
        descriptions = [mark.findtext(f'{kml}description') for mark in tree.iter(f'{kml}Placemark')]
        self.assertEqual(len(descriptions), 1)
        self.assertIn('Chat: Synthetic A (uaaa)', descriptions[0])
        self.assertIn('Message: Meet here', descriptions[0])
        self.assertIn('Message ID: id1', descriptions[0])

    def test_rows_for_rejects_duplicate_message_ids(self):
        with self.assertRaises(AssertionError):
            rows_for([message(1), message(1)])


if __name__ == '__main__':
    unittest.main()
