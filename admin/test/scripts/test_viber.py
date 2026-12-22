"""viber_call_remnants and viber_chats on synthetic stores (every value invented for the test): the
local user read from the Settings.data store of the same com.viber folder, the epoch of the time bomb
time, chat members, and the attachment and its preview, which share a file name.
"""
import pathlib
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from unittest import mock
from types import SimpleNamespace

from scripts.artifacts import viber as module
from scripts.ilapfuncs import convert_cocoa_core_data_ts_to_utc

VIBER = 'private/var/mobile/Containers/Shared/AppGroup/A/com.viber'
STORE = f'{VIBER}/database/Contacts.data'


def _settings(viber_folder, name, phone):
    path = viber_folder / 'settings' / 'Settings.data'
    path.parent.mkdir(parents=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE Data (key VARCHAR, value VARCHAR)')
    db.executemany('INSERT INTO Data VALUES (?, ?)', [('_myUserName', name), ('_myPhoneNumber', phone)])
    db.commit()
    db.close()
    return str(path)


class ViberCallRemnantsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _store(self, image):
        path = self.root / image / STORE
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.executescript('''
            CREATE TABLE ZRECENT (Z_PK INTEGER PRIMARY KEY, ZDATE TIMESTAMP, ZRECENTSLINE INTEGER,
                ZCALLLOGMESSAGE INTEGER, ZCALLTYPE VARCHAR, ZDURATION FLOAT);
            INSERT INTO ZRECENT VALUES (1, 700000000, NULL, NULL, 'outgoing_viber', 12.0);
            INSERT INTO ZRECENT VALUES (2, 700000100, NULL, NULL, 'incoming', 3.0);
            INSERT INTO ZRECENT VALUES (3, 700000200, NULL, NULL, NULL, 0.0);
            INSERT INTO ZRECENT VALUES (4, 700000300, 7, NULL, 'outgoing_viber', 1.0);
        ''')
        db.commit()
        db.close()
        return str(path)

    @staticmethod
    def _run(path, *others):
        context = SimpleNamespace(get_source_file_path=lambda name: path,
                                  get_files_found=lambda: [path, *others])
        return module.viber_call_remnants.__wrapped__(context)

    def test_outgoing_row_names_the_local_user(self):
        path = self._store('a')
        other = _settings(self.root / 'b' / VIBER, 'Other Account', '+15559999999')
        settings = _settings(self.root / 'a' / VIBER, 'Local Name', '+15550000000')
        headers, rows, source = self._run(path, other, settings)
        self.assertEqual(headers, (('Timestamp - UTC', 'datetime'), 'Caller', 'Call Type', 'Duration'))
        self.assertEqual(rows, [
            (convert_cocoa_core_data_ts_to_utc(700000000), 'Local Name, +15550000000', 'Outgoing Audio Call', 12.0),
            (convert_cocoa_core_data_ts_to_utc(700000100), None, 'Incoming Audio Call', 3.0),
            (convert_cocoa_core_data_ts_to_utc(700000200), None, None, 0.0),
        ])
        self.assertEqual(source, path)

    def test_no_settings_store(self):
        path = self._store('b')
        _, rows, _ = self._run(path)
        self.assertEqual(rows[0][1], '')


class SettingsLabelTest(unittest.TestCase):
    def test_a_negative_backup_time_is_not_labeled_utc(self):
        with tempfile.TemporaryDirectory() as folder:
            path = _settings(pathlib.Path(folder) / VIBER, 'Local Name', '+15550000000')
            db = sqlite3.connect(path)
            db.execute("INSERT INTO Data (key, value) VALUES ('_autoBackupLastRunTime', '-62135769600.0')")
            db.commit()
            db.close()
            context = SimpleNamespace(get_source_file_path=lambda name: path)
            _, rows, _ = module.viber_settings.__wrapped__(context)
            labels = {str(value): label for label, value in rows}
            self.assertEqual(labels['-62135769600.0'], '_autoBackupLastRunTime (as stored)')


class ViberChatsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        store = self.root / STORE
        store.parent.mkdir(parents=True)
        db = sqlite3.connect(store)
        db.executescript('''
            CREATE TABLE ZCONVERSATION (Z_PK INTEGER PRIMARY KEY, ZNAME, ZBEINGDELETED, ZFAVORITE,
                ZTIMEBOMBDURATION, ZINTERLOCUTOR);
            CREATE TABLE ZMEMBER (Z_PK INTEGER PRIMARY KEY, ZDISPLAYFULLNAME, ZDISPLAYSHORTNAME, ZNAME);
            CREATE TABLE ZPHONENUMBER (Z_PK INTEGER PRIMARY KEY, ZMEMBER, ZCANONIZEDPHONENUM, ZPHONE);
            CREATE TABLE Z_7PHONENUMINDEXES (Z_7CONVERSATIONS INTEGER, Z_12PHONENUMINDEXES INTEGER);
            CREATE TABLE ZVIBERMESSAGE (Z_PK INTEGER PRIMARY KEY, ZCONVERSATION, ZPHONENUMINDEX, ZDATE,
                ZSTATEDATE, ZSTATE, ZCALLTYPE, ZSYSTEMTYPE, ZMETADATA, ZTEXT, ZATTACHMENT, ZLOCATION,
                ZBEINGDELETED, ZTIMEBOMBDURATION, ZTIMEBOMBTIMESTAMP, ZLIKESCOUNT);
            CREATE TABLE ZRECENT (Z_PK INTEGER PRIMARY KEY, ZDATE, ZRECENTSLINE, ZCALLLOGMESSAGE,
                ZCALLTYPE, ZDURATION);
            CREATE TABLE ZRECENTSLINE (Z_PK INTEGER PRIMARY KEY, ZDATE, ZCALLTYPE, ZPHONENUMBER);
            CREATE TABLE ZVIBERLOCATION (Z_PK INTEGER PRIMARY KEY, ZLATITUDE, ZLONGITUDE, ZADDRESS);
            CREATE TABLE ZATTACHMENT (Z_PK INTEGER PRIMARY KEY, ZNAME, ZTYPE, ZFILESIZE);

            INSERT INTO ZCONVERSATION VALUES (1, 'Group', 0, 0, NULL, NULL), (2, NULL, 0, 0, NULL, NULL);
            INSERT INTO ZMEMBER VALUES (1, 'Ann Example', 'Ann', NULL), (2, NULL, NULL, NULL);
            INSERT INTO ZPHONENUMBER VALUES (1, 1, NULL, '+15550000001'), (2, 2, NULL, '+15550000002');
            INSERT INTO Z_7PHONENUMINDEXES VALUES (1, 1), (1, 2);
            INSERT INTO ZATTACHMENT VALUES (1, 'both.jpg', 'picture', 10), (2, 'small.jpg', 'picture', 10);
            INSERT INTO ZVIBERLOCATION VALUES (1, 1.5, 2.5, '1 Example Street');
            INSERT INTO ZVIBERMESSAGE (Z_PK, ZCONVERSATION, ZPHONENUMINDEX, ZDATE, ZSTATE, ZATTACHMENT,
                ZLOCATION, ZTIMEBOMBTIMESTAMP) VALUES
                (1, 1, 1, 700000000, 'received', 1, 1, 731536000),
                (2, 1, NULL, 700000100, 'delivered', 2, NULL, NULL),
                (3, 2, NULL, 700000200, 'received', NULL, NULL, NULL);
        ''')
        db.commit()
        db.close()
        self.settings = _settings(self.root / VIBER, 'Local Name', '+15550000000')
        preview = self.root / VIBER / 'AttachmentsPreview'
        full = self.root / 'private/var/mobile/Containers/Data/Application/B/Documents/Attachments'
        self.files = [str(preview / 'both.jpg'), str(preview / 'small.jpg'), str(full / 'both.jpg')]
        for name in self.files:
            pathlib.Path(name).parent.mkdir(parents=True, exist_ok=True)
            pathlib.Path(name).write_bytes(b'x')
        self.store = str(store)

    def _rows(self, files):
        context = SimpleNamespace(get_source_file_path=lambda name: self.store,
                                  get_files_found=lambda: [self.store, *files])
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name=None: path):
            headers, rows, _ = module.viber_chats.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row, strict=True)) for row in rows]

    def test_outgoing_sender_is_the_local_user(self):
        rows = self._rows([self.settings])
        self.assertEqual([r['Sender or Called Party (Display Full Name)'] for r in rows],
                         ['Ann Example', 'Local Name', None])
        self.assertEqual(rows[1]['Sender or Called Party (Phone)'], '+15550000000')

    def test_outgoing_call_shows_the_stored_other_party(self):
        db = sqlite3.connect(self.store)
        db.executemany('''INSERT INTO ZVIBERMESSAGE (Z_PK, ZCONVERSATION, ZPHONENUMINDEX, ZDATE, ZSTATE, ZCALLTYPE,
            ZSYSTEMTYPE) VALUES (?, 1, ?, 700000300, ?, ?, 'systemCallLog')''', [
            (4, 1, 'send', 'outgoing_viber'),
            (5, 2, 'delivered', 'outgoing_viber_with_video'),
            (6, None, 'send', 'outgoing_viber'),
            (7, 1, 'received', 'incoming')])
        db.commit()
        db.close()
        rows = self._rows([self.settings])
        shown = [tuple(r[f'Sender or Called Party ({c})'] for c in ('Display Full Name', 'Display Short Name', 'Phone'))
                 for r in rows]
        self.assertEqual(shown[1], ('Local Name', '', '+15550000000'))
        self.assertEqual(shown[3:], [('Ann Example', 'Ann', '+15550000001'), (None, None, '+15550000002'),
                                     (None, None, None), ('Ann Example', 'Ann', '+15550000001')])
        self.assertEqual([r['State'] for r in rows[3:]], ['Outgoing', 'Outgoing', 'Outgoing', 'Incoming'])

    def test_chat_columns(self):
        rows = self._rows([self.settings])
        names = 'Senders, Interlocutor and Local User'
        self.assertEqual(rows[0][names], 'Ann Example, Local Name')
        self.assertEqual(rows[0][f'{names} Phone(s)'], '+15550000001, +15550000000')
        self.assertEqual(rows[0]['Linked Chat Members'], '+15550000002, Ann Example')
        # a chat with no named member: the local user alone, never the word None
        self.assertEqual(rows[2][names], 'Local Name')
        self.assertEqual(rows[2]['Linked Chat Members'], '')
        self.assertEqual(self._rows([])[2][names], '')

    def test_time_bomb_time_uses_the_core_data_epoch(self):
        row = self._rows([self.settings])[0]
        self.assertEqual(row['Message Time Bomb Timestamp - UTC'], convert_cocoa_core_data_ts_to_utc(731536000))

    def test_preview_is_never_shown_as_the_attachment(self):
        rows = self._rows([self.settings, *self.files])
        self.assertEqual((rows[0]['Attachment'], rows[0]['Attachment Preview']), (self.files[2], self.files[0]))
        self.assertEqual((rows[1]['Attachment'], rows[1]['Attachment Preview']), ('', self.files[1]))
        self.assertEqual((rows[2]['Attachment'], rows[2]['Attachment Preview']), ('', ''))

    def test_location_address(self):
        rows = self._rows([self.settings])
        self.assertEqual([r['Location Address'] for r in rows], ['1 Example Street', None, None])

    def test_two_chats_with_the_same_names_stay_apart(self):
        db = sqlite3.connect(self.store)
        db.execute('INSERT INTO ZCONVERSATION VALUES (3, NULL, 0, 0, NULL, NULL)')
        db.execute("INSERT INTO ZVIBERMESSAGE (Z_PK, ZCONVERSATION, ZDATE, ZSTATE) VALUES (4, 3, 700000300, 'received')")
        db.commit()
        db.close()
        rows = self._rows([self.settings])
        self.assertEqual(rows[2]['Senders, Interlocutor and Local User'], rows[3]['Senders, Interlocutor and Local User'])
        self.assertEqual([row['Conversation'] for row in rows],
                         ['Group (chat 1)', 'Group (chat 1)', 'Local Name (chat 2)', 'Local Name (chat 3)'])

    def test_conversation_view_names_real_columns(self):
        view = module.__artifacts_v2__['viber_chats']['data_views']['conversation']
        names = self._rows([self.settings])[0]
        self.assertEqual(view['extraColumns'], ['Attachment Preview'])
        for column in [value for key, value in view.items() if key.endswith('Column')] + view['extraColumns']:
            self.assertIn(column, names)

    def test_a_video_message_shows_its_jpg_preview(self):
        db = sqlite3.connect(self.store)
        db.execute("UPDATE ZATTACHMENT SET ZNAME = 'small.mp4', ZTYPE = 'video' WHERE Z_PK = 2")
        db.commit()
        db.close()
        row = self._rows([self.settings, *self.files])[1]
        self.assertEqual((row['Attachment'], row['Attachment Preview']), ('', self.files[1]))
        self.assertEqual(self._unlinked(self.files[:2]), [])

    def _unlinked(self, files):
        context = SimpleNamespace(get_source_file_path=lambda name: self.store,
                                  get_files_found=lambda: [self.store, *files])
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name=None: path):
            headers, rows, _ = module.viber_unlinked_media.__wrapped__(context)
        self.assertEqual(len(headers), 5)
        return [row[1:] for row in rows]

    def _add(self, folder, name):
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'xy')
        return str(path)

    def test_files_no_message_names(self):
        db = sqlite3.connect(self.store)
        db.execute("INSERT INTO ZATTACHMENT VALUES (3, 'orphan.jpg', 'picture', 10)")
        db.commit()
        db.close()
        apps = self.root / 'private/var/mobile/Containers/Data/Application'
        for name, identifier in (('B', 'com.viber'), ('C', 'com.example.other')):
            (apps / name).mkdir(parents=True, exist_ok=True)
            (apps / name / '.com.apple.mobile_container_manager.metadata.plist').write_bytes(
                plistlib.dumps({'MCMMetadataIdentifier': identifier}))
        files = self.files + [
            self._add(self.root / VIBER / 'AttachmentsPreview', 'orphan.jpg'),
            self._add(apps / 'B/Documents/Attachments', 'left.jpg'),
            self._add(apps / 'B/Documents/Attachments', '._left.jpg'),
            self._add(apps / 'C/Documents/Attachments', 'another_app.jpg'),
            self._add(apps / 'D/Documents/Attachments', 'unidentified.jpg'),
            self._add(apps / 'com.viber/Documents/Attachments', 'backup.jpg')]
        self.assertCountEqual(self._unlinked(files), [
            ('AttachmentsPreview', 'orphan.jpg', 2, 'Linked to no message'),
            ('Attachments', 'left.jpg', 2, 'None'),
            ('Attachments', 'backup.jpg', 2, 'None')])

    def test_nothing_is_reported_when_a_table_cannot_be_read(self):
        left = self._add(self.root / VIBER / 'AttachmentsPreview', 'left.jpg')
        self.assertEqual(len(self._unlinked([left])), 1)
        for table in ('ZATTACHMENT', 'ZVIBERMESSAGE'):
            db = sqlite3.connect(self.store)
            db.execute(f'DROP TABLE {table}')
            db.commit()
            db.close()
            self.assertEqual(self._unlinked([left]), [], table)


if __name__ == '__main__':
    unittest.main()
