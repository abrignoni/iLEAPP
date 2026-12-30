"""Life360 chat photos, dates and thread IDs, and the location headers of both log kinds.

Every database, log line, identifier and address here is invented; coordinates are in the ocean.
"""
import base64
import hashlib
import json
import plistlib
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from urllib.parse import quote as percent_encode

from scripts.artifacts import life360
from scripts.search_files import FileSeekerDir

MAIN = 'com.life360.safetymap 2024-01-02--00-00-00-000.log'
LPSE = 'com.life360.safetymap.sidecar-lpse 2024-01-02--00-00-00-000.log'
URL = 'https://photos.example.invalid/synthetic/one.jpg'
COCOA = datetime(2001, 1, 1, tzinfo=timezone.utc).timestamp()
SCHEMA = '''
CREATE TABLE ZCHATMEMBER (Z_PK INTEGER PRIMARY KEY, ZISLOGGEDINUSER INTEGER, ZFIRSTNAME, ZLASTNAME);
CREATE TABLE ZCHATMESSAGE (Z_PK INTEGER PRIMARY KEY, ZDATE, ZMESSAGETEXT, ZMESSAGEID, ZSENTSTATUSASINTEGER,
  ZISREAD, ZISLOCALLYDELETED, ZISLIKED, ZACTION, ZPHOTO, ZSENDER, ZTHREAD);
CREATE TABLE ZCHATMESSAGELOCATION (Z_PK INTEGER PRIMARY KEY, ZMESSAGE, ZNAME, ZLATITUDE, ZLONGITUDE);
INSERT INTO ZCHATMEMBER VALUES (1, 1, 'Pat', 'Example'), (2, 0, 'Sam', 'Example');
INSERT INTO ZCHATMESSAGE VALUES (1, 1000, 'one', 'm1', 2, 1, 0, 0, NULL, 7, 1, 5),
  (2, 2000, 'two', 'm2', 3, 0, 0, 0, NULL, NULL, 2, 5);
'''
EXTRAS = f'''
CREATE TABLE ZCHATMESSAGERECEIVERSTATUS (Z_PK INTEGER PRIMARY KEY, ZMESSAGE, ZRECEIVER, ZDELIVEREDDATE, ZREADDATE);
CREATE TABLE ZCHATMESSAGEPHOTO (Z_PK INTEGER PRIMARY KEY, ZMESSAGE, ZREMOTEURL);
CREATE TABLE ZCHATMESSAGETHREAD (Z_PK INTEGER PRIMARY KEY, ZTHREADID);
INSERT INTO ZCHATMESSAGERECEIVERSTATUS VALUES (1, 1, 2, 1020, NULL), (2, 1, 3, 1010, 1100), (3, 2, 1, NULL, NULL);
INSERT INTO ZCHATMESSAGEPHOTO VALUES (7, 1, '{URL}');
INSERT INTO ZCHATMESSAGETHREAD VALUES (5, 'synthetic-thread');
'''


def _rows(artifact, root, staged, search=None):
    seeker = FileSeekerDir(str(root), str(staged))
    paths = life360.__artifacts_v2__[artifact]['paths']
    found = [str(path) for pattern in paths for path in seeker.search(pattern)]
    context = SimpleNamespace(get_files_found=lambda: found, get_seeker=lambda: search or seeker,
                              get_relative_path=lambda path: str(Path(path).relative_to(staged)))
    with patch.object(life360, 'check_in_media', create=True,
                      side_effect=lambda path: Path(path).parts[-6] + '/' + Path(path).name), \
            patch.object(life360, 'check_in_embedded_media', side_effect=lambda path, data: data.decode()):
        headers, rows, _ = getattr(life360, artifact).__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


def _header(when, mode, bssid='', network=''):
    return {'flags': {'preciseLocation': 'fullAccuracy'}, 'device': {'userActivity': 'unknown', 'battery': 50},
            'geolocation': {'timestamp': when, 'lat': 0.5, 'lon': -150.5, 'alt': 1.5, 'speed': 2.5,
                            'heading': 90, 'accuracy': 5, 'vertical_accuracy': 3, 'age': 1},
            'geolocation_meta': {'lmode': mode, 'wssid': bssid, 'reqssid': network}}


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root, self.staged = Path(folder.name) / 'in', Path(folder.name) / 'data'
        self.app = self.root / 'Containers/Data/Application/APP-ONE'

    def _picture(self, file_name, text):
        folder = self.root / 'Containers/Shared/AppGroup/GROUP/Library/Caches/com.life360.datakit.cache'
        folder.mkdir(parents=True, exist_ok=True)
        (folder / file_name).write_text(text)


class ChatTests(Case):
    def _store(self, *scripts):
        path = self.app / 'Library/Application Support/Messaging.sqlite'
        path.parent.mkdir(parents=True)
        connection = sqlite3.connect(path)
        for script in scripts:
            connection.executescript(script)
        connection.close()

    def _cache(self, app, url):
        folder = self.root / 'Containers/Data/Application' / app / 'Library/Caches/com.hackemist.SDImageCache/default'
        folder.mkdir(parents=True, exist_ok=True)
        name = hashlib.md5(url.encode(), usedforsecurity=False).hexdigest() + '.jpg'
        (folder / name).write_bytes(b'synthetic')
        return name

    def test_dates_photo_thread_and_status_are_on_the_message(self):
        self._store(SCHEMA, EXTRAS)
        self._cache('APP-TWO', URL)
        name = self._cache('APP-ONE', URL)
        self._cache('APP-ONE', URL + '?other')
        one, two = _rows('life360ChatMessages', self.root, self.staged)
        self.assertEqual(one['Photo'], 'APP-ONE/' + name)
        self.assertEqual(one['Photo URL'], URL)
        self.assertEqual(one['Earliest Delivered Date'], datetime.fromtimestamp(COCOA + 1010, timezone.utc))
        self.assertEqual(one['Earliest Read Date'], datetime.fromtimestamp(COCOA + 1100, timezone.utc))
        self.assertEqual((one['Thread Row Number'], one['App Thread ID'], one['Sent Status']),
                         (5, 'synthetic-thread', 2))
        self.assertEqual((one['Message'], one['Message ID'], one['Direction']), ('one', 'm1', 'Outgoing'))
        self.assertEqual((two['Photo'], two['Photo URL'], two['Earliest Delivered Date'], two['Earliest Read Date']),
                         ('', None, '', ''))
        self.assertEqual((two['Sent Status'], two['Message ID'], two['Direction']), (3, 'm2', 'Incoming'))

    def test_picture_cached_only_by_another_app_is_not_shown(self):
        self._store(SCHEMA, EXTRAS)
        self._cache('APP-TWO', URL)
        one = _rows('life360ChatMessages', self.root, self.staged)[0]
        self.assertEqual((one['Photo'], one['Photo URL']), ('', URL))

    def test_store_without_the_added_tables_keeps_its_messages(self):
        self._store(SCHEMA)
        rows = _rows('life360ChatMessages', self.root, self.staged)
        self.assertEqual([row['Message'] for row in rows], ['one', 'two'])
        self.assertEqual({row[name] for row in rows for name in ('Photo', 'Photo URL', 'App Thread ID',
                                                                 'Earliest Delivered Date')}, {'', None})

    def test_conversation_view_names_reported_columns(self):
        self._store(SCHEMA, EXTRAS)
        view = life360.__artifacts_v2__['life360ChatMessages']['data_views']['conversation']
        row = _rows('life360ChatMessages', self.root, self.staged)[0]
        for role, column in view.items():
            if role.endswith('Column'):
                self.assertIn(column, row)

    def test_members_show_the_avatar_either_cache_holds(self):
        self._store(f'''
            CREATE TABLE ZCHATCIRCLE (Z_PK INTEGER PRIMARY KEY, ZNAME);
            CREATE TABLE ZCHATMEMBER (Z_PK INTEGER PRIMARY KEY, ZFIRSTNAME, ZLASTNAME, ZEMAIL, ZPHONE, ZMEMBERID,
              ZAVATARURL, ZISLOGGEDINUSER, ZISADMIN, ZCIRCLE);
            INSERT INTO ZCHATCIRCLE VALUES (3, 'Example Circle');
            INSERT INTO ZCHATMEMBER VALUES (1, 'Pat', 'Example', NULL, NULL, 'p', '{URL}', 1, 0, 3),
              (2, 'Sam', 'Example', NULL, NULL, 's', '{URL}?two', 0, 1, 3),
              (3, 'Kim', 'Example', NULL, NULL, 'k', NULL, 0, 0, 3),
              (4, 'Lee', 'Example', NULL, NULL, 'l', 'https://a.example.invalid/x_1.png?fd=2', 0, 0, 3),
              (5, 'Max', 'Example', NULL, NULL, 'm', 'https://a.example.invalid/y.png?fd=2', 0, 0, 3),
              (6, 'Ned', 'Example', NULL, NULL, 'n', 'https://a.example.invalid/z.png', 0, 0, 3);
        ''')
        for file_name, content in (
                ('https%3A%2F%2Fa%2Eexample%2Einvalid%2Fx%5F1%2Epng', b'without query'),
                ('https%3A%2F%2Fa%2Eexample%2Einvalid%2Fy%2Epng%3Ffd%3D2', b'with query'),
                ('https%3A%2F%2Fphotos%2Eexample%2Einvalid%2Fsynthetic%2Fone%2Ejpg', b'small copy')):
            self._picture(file_name, json.dumps({'data': base64.b64encode(content).decode()}))
        self._picture('https%3A%2F%2Fa%2Eexample%2Einvalid%2Fz%2Epng', '{cut')
        name = self._cache('APP-ONE', URL)
        self._cache('APP-TWO', URL + '?two')
        rows = _rows('life360Members', self.root, self.staged)
        self.assertEqual([tuple(row[column] for column in ('First Name', 'Member ID', 'Avatar', 'Avatar URL',
                                                           'Local User', 'Admin', 'Circle Name')) for row in rows],
                         [('Pat', 'p', 'APP-ONE/' + name, URL, 'Yes', '', 'Example Circle'),
                          ('Sam', 's', 'small copy', URL + '?two', '', 'Yes', 'Example Circle'),
                          ('Kim', 'k', '', None, '', '', 'Example Circle'),
                          ('Lee', 'l', 'without query', 'https://a.example.invalid/x_1.png?fd=2', '', '',
                           'Example Circle'),
                          ('Max', 'm', 'with query', 'https://a.example.invalid/y.png?fd=2', '', '',
                           'Example Circle'),
                          ('Ned', 'n', '', 'https://a.example.invalid/z.png', '', '', 'Example Circle')])
        # a recorded test case has the files found by paths and a mock in place of the seeker
        rows = _rows('life360Members', self.root, self.staged.with_name('case'), search=MagicMock())
        self.assertEqual([row['Avatar'] for row in rows],
                         ['small copy', 'small copy', '', 'without query', 'with query', ''])

    def test_dates_keep_their_fractions_and_a_moved_one_is_not_a_second_message(self):
        self._store(SCHEMA, EXTRAS)
        path = self.app / 'Library/Application Support/Messaging.sqlite'
        writer = sqlite3.connect(path)
        self.addCleanup(writer.close)
        writer.execute('PRAGMA journal_mode=WAL')
        for change in ('UPDATE ZCHATMESSAGE SET ZDATE = ZDATE + 0.25',
                       'UPDATE ZCHATMESSAGERECEIVERSTATUS SET ZDELIVEREDDATE = 1010.125 WHERE Z_PK = 2',
                       'UPDATE ZCHATMESSAGE SET ZDATE = ZDATE + 0.25',
                       'DELETE FROM ZCHATMESSAGE WHERE Z_PK = 2'):
            writer.execute(change)
            writer.commit()
        rows = _rows('life360ChatMessages', self.root, self.staged)
        self.assertEqual([(row['Message'], row['Record Origin'], row['Timestamp']) for row in rows],
                         [('one', 'Live', datetime.fromtimestamp(COCOA + 1000.5, timezone.utc)),
                          ('two', 'Recovered', datetime.fromtimestamp(COCOA + 2000.5, timezone.utc))])
        self.assertEqual(rows[0]['Earliest Delivered Date'], datetime.fromtimestamp(COCOA + 1010.125, timezone.utc))


class PictureTests(Case):
    ME, SAM, TWO_PETS, PET, NOBODY = (f'{number}0000000-0000-4000-8000-000000000000' for number in range(1, 6))
    HOST = 'https://a.example.invalid'

    def _cache_file(self, url, entry):
        self._picture(percent_encode(url, safe='').replace('.', '%2E').replace('_', '%5F'), entry)

    def _entry(self, text, when=1000.5):
        return json.dumps({'data': base64.b64encode(text.encode()).decode(), 'lastRetrieved': when})

    def test_each_picture_has_the_entry_that_shares_its_url_or_id(self):
        preferences = self.app / 'Library/Preferences/com.life360.safetymap.plist'
        preferences.parent.mkdir(parents=True)
        preferences.write_bytes(plistlib.dumps({
            'com.life360.datakit.CurrentUser.Type': json.dumps([{
                'id': self.ME, 'firstName': 'Pat', 'lastName': 'Example',
                'avatar': f'{self.HOST}/img/{self.ME}/now.png?fd=2'}]).encode(),
            'kL360UserDefaultsStorebrazeCache': {
                'active_circle_member_list': [{'user_id': self.ME, 'first_name': 'Pat', 'last_name': 'Example'},
                                              {'user_id': self.SAM, 'first_name': 'Sam'}],
                'pet-profiles-client': [{'pet_name': 'Rex', 'pet_photo': f'{self.HOST}/{self.PET}/t1.png'},
                                        {'pet_name': 'Ace', 'pet_photo': f'{self.HOST}/{self.TWO_PETS}/t2.png'},
                                        {'pet_name': 'Bo', 'pet_photo': f'{self.HOST}/{self.TWO_PETS}/t3.png'}]}}))
        for name in (f'img/{self.ME}/now.png', f'img/{self.ME}/other.png', f'img/{self.SAM}/a.png',
                     f'{self.TWO_PETS}/t3.png', f'{self.TWO_PETS}/13.png', f'{self.PET}/t1.png',
                     f'{self.PET}/11.png', f'img/{self.NOBODY}/c.png'):
            self._cache_file(f'{self.HOST}/{name}', self._entry(name[-7:]))
        rows = {row['Picture URL'].removeprefix(self.HOST + '/'): row
                for row in _rows('life360CachedPictures', self.root, self.staged)}
        self.assertEqual({name: (row['Linked Entry Name'], row['Linked Entry'], row['Matched On'], row['ID in URL'])
                          for name, row in rows.items()}, {
            f'img/{self.ME}/now.png': ('Pat Example', 'CurrentUser', 'URL without query', self.ME),
            f'img/{self.ME}/other.png': ('Pat Example', 'CurrentUser', 'ID in URL', self.ME),
            f'img/{self.SAM}/a.png': ('Sam', 'active_circle_member_list', 'ID in URL', self.SAM),
            f'{self.TWO_PETS}/t3.png': ('Bo', 'pet-profiles-client', 'URL', self.TWO_PETS),
            f'{self.TWO_PETS}/13.png': ('', 'pet-profiles-client', 'ID in URL', self.TWO_PETS),
            f'{self.PET}/t1.png': ('Rex', 'pet-profiles-client', 'URL', self.PET),
            f'{self.PET}/11.png': ('Rex', 'pet-profiles-client', 'ID in URL', self.PET),
            f'img/{self.NOBODY}/c.png': ('', '', '', self.NOBODY)})
        self.assertTrue(all(name.endswith(row['Picture']) for name, row in rows.items()))
        self.assertEqual({row['Last Retrieved'] for row in rows.values()},
                         {datetime.fromtimestamp(COCOA + 1000.5, timezone.utc)})

    def _linked(self, preferences, *names):
        """{picture name: (Linked Entry Name, Linked Entry, Matched On)} for these preferences."""
        path = self.app / 'Library/Preferences/com.life360.safetymap.plist'
        path.parent.mkdir(parents=True)
        path.write_bytes(plistlib.dumps(preferences))
        for name in names:
            self._cache_file(f'{self.HOST}/{name}', self._entry(name))
        return {row['Picture']: (row['Linked Entry Name'], row['Linked Entry'], row['Matched On'])
                for row in _rows('life360CachedPictures', self.root, self.staged)}

    def test_a_stored_url_that_is_not_text_keeps_the_picture_rows(self):
        self.assertEqual(self._linked({
            'com.life360.datakit.CurrentUser.Type': [{'id': self.ME, 'firstName': 'Pat', 'avatar': 5}],
            'kL360UserDefaultsStorebrazeCache': {'pet-profiles-client': [
                {'pet_name': 'Rex', 'pet_photo': {'synthetic': 1}},
                {'pet_name': 'Ace', 'pet_photo': f'{self.HOST}/{self.PET}/t1.png'}]}},
            f'img/{self.ME}/a.png', f'{self.PET}/t1.png'), {
                f'img/{self.ME}/a.png': ('Pat', 'CurrentUser', 'ID in URL'),
                f'{self.PET}/t1.png': ('Ace', 'pet-profiles-client', 'URL')})

    def test_name_and_entry_matched_by_id_come_from_the_same_entry(self):
        self.assertEqual(self._linked({
            'com.life360.datakit.CurrentUser.Type': [{'id': self.ME}, {'id': self.SAM}],
            'kL360UserDefaultsStorebrazeCache': {'active_circle_member_list': [
                {'user_id': self.ME, 'first_name': 'Pat'}]}},
            f'img/{self.ME}/a.png', f'img/{self.SAM}/b.png'), {
                f'img/{self.ME}/a.png': ('Pat', 'active_circle_member_list', 'ID in URL'),
                f'img/{self.SAM}/b.png': ('', 'CurrentUser', 'ID in URL')})

    def test_active_circle_members_with_the_pictures_that_carry_their_id(self):
        preferences = self.app / 'Library/Preferences/com.life360.safetymap.plist'
        preferences.parent.mkdir(parents=True)
        updated = datetime(2024, 1, 2, 3, 4, 5)
        braze = {
            'active-circle-id': 'circle-two', 'active-circle-name': 'Example Circle',
            'member_count_by_circle': [{'circle_id': 'circle-one', 'last_updated': datetime(2023, 1, 1)},
                                       {'circle_id': 'circle-two', 'last_updated': updated}],
            'active_circle_member_list': [
                {'user_id': self.ME, 'first_name': 'Pat', 'last_name': 'Example', 'role': 'synthetic',
                 'is_self': True, 'is_admin': False},
                {'user_id': self.SAM, 'first_name': 'Sam', 'is_self': False, 'is_admin': True},
                {'first_name': 'Kim', 'user_id': [7]}]}
        preferences.write_bytes(plistlib.dumps({'kL360UserDefaultsStorebrazeCache': braze}))
        for name in (f'img/{self.ME}/a.png', f'img/{self.ME}/b.png', f'img/{self.NOBODY}/c.png', 'd.png'):
            self._cache_file(f'{self.HOST}/{name}', self._entry(name[-5:]))
        rows = _rows('life360ActiveCircleMembers', self.root, self.staged)
        self.assertEqual([(row['First Name'], row['Last Name'], row['Local User'], row['Admin'],
                           row['Role (as stored)'], row['Member ID'], sorted(row['Picture'])) for row in rows],
                         [('Pat', 'Example', 'Yes', 'No', 'synthetic', self.ME, ['a.png', 'b.png']),
                          ('Sam', '', 'No', 'Yes', '', self.SAM, []), ('Kim', '', '', '', '', '', [])])
        self.assertEqual({(row['Circle Name'], row['Circle ID'], row['Circle Entry Last Updated']) for row in rows},
                         {('Example Circle', 'circle-two', updated.replace(tzinfo=timezone.utc))})
        # older app versions keep the dictionary without the list
        del braze['active_circle_member_list']
        preferences.write_bytes(plistlib.dumps({'kL360UserDefaultsStorebrazeCache': braze}))
        self.assertEqual(_rows('life360ActiveCircleMembers', self.root, self.staged.with_name('older')), [])

    def test_a_file_that_cannot_be_read_keeps_its_row(self):
        self._cache_file(f'{self.HOST}/a_1.png', '{cut')
        self._cache_file(f'{self.HOST}/b.png', self._entry('b'))
        with patch.object(life360, 'logfunc') as log:
            rows = _rows('life360CachedPictures', self.root, self.staged)
        self.assertEqual(sorted((row['Picture URL'], row['Picture'], row['ID in URL'], row['Linked Entry'])
                                for row in rows),
                         [(f'{self.HOST}/a_1.png', '', '', ''), (f'{self.HOST}/b.png', 'b', '', '')])
        self.assertEqual(log.call_count, 1)


class HeaderTests(Case):
    def _log(self, name, *lines):
        path = self.app / 'Library/Logs' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'\n'.join(line if isinstance(line, bytes) else line.encode() for line in lines) + b'\n')

    @staticmethod
    def _request(document, quote=''):
        value = document if isinstance(document, str) else base64.b64encode(json.dumps(document).encode()).decode()
        return (f'2024-01-02T10:20:31.000-0400 Sidecar-LPSE[1:2] I | {quote}HTTP header: ["Accept": "*/*", '
                f'"X-UserContext": "{value}", "User-Agent": "synthetic"]{quote}')

    def test_sidecar_headers_are_locations_with_their_wifi_values(self):
        self._log(MAIN, '2024-01-02 10:20:31.000-0400 Life360[1:2] I LOCATION | X-UserContext header set: '
                  + json.dumps(_header(1704204030, 'drive')))
        self._log(LPSE, b'a byte that is not UTF-8 \xff',
                  self._request(_header(1704204031.5, 'heartbeat', '2:0:5e:0:53:1', 'Synthetic Net')),
                  self._request('bm90IGpzb24='), self._request(_header(1704204032, 'srt'), quote='"'))
        with patch.object(life360, 'logfunc') as log:
            rows = _rows('life360Locations', self.root, self.staged)
        self.assertEqual([call.args[0] for call in log.call_args_list],
                         [f'Life360: 1 X-UserContext value(s) could not be read as JSON in {LPSE}'])
        self.assertEqual([row['Location Mode'] for row in rows], ['drive', 'heartbeat', 'srt'])
        row = rows[1]
        self.assertEqual(row['Timestamp'], datetime(2024, 1, 2, 14, 0, 31, 500000, tzinfo=timezone.utc))
        self.assertEqual([row[name] for name in ('Latitude', 'Longitude', 'Altitude', 'Speed (mps)', 'Heading',
                                                 'Vertical Accuracy (as stored)', 'Age')],
                         [0.5, -150.5, 1.5, 2.5, 90, 3, 1])
        self.assertEqual((row['geolocation_meta.wssid (as stored)'], row['geolocation_meta.reqssid (as stored)']),
                         ('2:0:5e:0:53:1', 'Synthetic Net'))
        self.assertEqual(rows[0]['geolocation_meta.wssid (as stored)'], '')

    def test_battery_and_location_rows_name_the_kind_of_log(self):
        self._log(MAIN, 'X-UserContext header set: ' + json.dumps(_header(1704204030, 'drive')))
        self._log(LPSE, self._request(_header(1704204031, 'heartbeat')))
        for artifact in ('life360DeviceBattery', 'life360Locations'):
            rows = _rows(artifact, self.root, self.staged)
            self.assertEqual([(row['Timestamp'].second, row['Log Kind']) for row in rows],
                             [(30, 'main'), (31, 'sidecar-lpse')])
        self.assertEqual([row['device.battery (as stored)']
                          for row in _rows('life360DeviceBattery', self.root, self.staged)], [50, 50])


if __name__ == '__main__':
    unittest.main()
