"""WhatsApp - Messages with two app group containers, one ChatStorage.sqlite each, built by
synthetic_whatsapp_two_apps.py (every value invented)."""
from contextlib import closing
import fnmatch
import os
import pathlib
import plistlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts.context import Context  # noqa: E402  # pylint: disable=wrong-import-position
from scripts.artifacts import whatsApp as parser  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_two_apps as fx  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_lid  # noqa: E402  # pylint: disable=wrong-import-position


class TwoAppsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.rel = lambda path: os.path.relpath(path, self.root)   # Context.get_relative_path
        self.raw_rows = 0   # rows returned by the last run, before they are keyed by message

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _run(self, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=self.rel)
        with mock.patch.object(parser, 'check_in_media', side_effect=lambda path, name='': f'media:{path}'):
            headers, rows, source = parser.whatsAppMessages.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.raw_rows = len(rows)
        return {row[names.index('Message')] or f"type {row[names.index('Message Type (as stored)')]} "
                f"{row[names.index('Conversation Key')]}": dict(zip(names, row)) for row in rows}, source

    def test_both_databases_are_read(self):
        built = fx.build(self.root)
        rows, _ = self._run(built['files'])
        self.assertEqual((self.raw_rows, len(rows)), (8, 8))
        for label in ('first', 'second'):
            for text in ('hello', 'reply', 'group'):
                self.assertIn(f'{label} {text}', rows)

    def test_app_group_from_the_metadata_plist(self):
        built = fx.build(self.root)
        rows, source = self._run(built['files'])
        self.assertEqual(rows['first hello']['App Group ID'], fx.FIRST_ID)
        self.assertEqual(rows['second hello']['App Group ID'], '')   # no plist in that container
        self.assertEqual(rows['first hello']['Conversation Key'], f'{fx.FIRST_UUID}/{fx.CHAT_JID}')
        self.assertEqual(rows['second hello']['Conversation Key'], f'{fx.SECOND_UUID}/{fx.CHAT_JID}')
        self.assertEqual(source.split('\n'), [
            str(built['first'] / 'ChatStorage.sqlite'), str(built['first'] / 'ContactsV2.sqlite'),
            str(built['first'] / fx.MCM_PLIST),
            str(built['second'] / 'ChatStorage.sqlite'), str(built['second'] / 'CallHistory.sqlite')])

    def test_app_group_from_the_itunes_backup_folder_name(self):
        built = fx.build(self.root, 'itunes')
        rows, source = self._run(built['files'])
        self.assertEqual(rows['first hello']['App Group ID'], fx.FIRST_ID)
        self.assertEqual(rows['second hello']['App Group ID'], fx.SECOND_ID)
        self.assertEqual(rows['second hello']['Conversation Key'], f'{fx.SECOND_ID}/{fx.CHAT_JID}')
        self.assertNotIn(fx.MCM_PLIST, source)

    def test_an_unreadable_plist_leaves_the_app_group_blank(self):
        built = fx.build(self.root)
        (built['first'] / fx.MCM_PLIST).write_bytes(b'not a plist')
        rows, source = self._run(built['files'])
        self.assertEqual(rows['first hello']['App Group ID'], '')
        self.assertEqual(rows['first hello']['Conversation Key'], f'{fx.FIRST_UUID}/{fx.CHAT_JID}')
        self.assertNotIn(fx.MCM_PLIST, source)

    def test_quotes_resolve_in_their_own_database(self):
        rows, _ = self._run(fx.build(self.root)['files'])
        self.assertEqual(rows['first reply']['Quoted Message'], 'first hello')
        self.assertEqual(rows['second reply']['Quoted Message'], 'second hello')

    def test_address_book_of_the_same_container_only(self):
        rows, _ = self._run(fx.build(self.root)['files'])
        self.assertEqual(rows['first group']['Group Sender Address Book Name'], 'Book of first')
        self.assertEqual(rows['second group']['Group Sender Address Book Name'], '')

    def test_call_history_of_the_same_container_only(self):
        rows, _ = self._run(fx.build(self.root)['files'])
        calls = {key: (row['Call ID'], row['App Group ID']) for key, row in rows.items()
                 if row['Message Type (as stored)'] == 59}
        self.assertEqual(sorted(calls.values()), [('', fx.FIRST_ID), ('CALL1', '')])

    def test_media_of_the_other_container_is_not_attached(self):
        built = fx.build(self.root)
        rows, _ = self._run(built['files'])
        media = built['first'] / 'Message' / pathlib.Path(*fx.MEDIA.split('/'))
        self.assertEqual(rows['first reply']['Attachment File'], f'media:{media}')
        self.assertEqual(rows['second reply']['Attachment File'], '')
        self.assertEqual(rows['second reply']['Local Path To Media'], fx.MEDIA)

    def test_with_one_database_a_media_file_of_another_container_is_not_attached(self):
        built = fx.build(self.root)
        files = [f for f in built['files'] if f != str(built['first'] / 'ChatStorage.sqlite')]
        rows, _ = self._run(files)
        self.assertEqual(rows['second reply']['Attachment File'], '')

    def test_two_containers_with_the_same_app_group_keep_their_chats_apart(self):
        built = fx.build(self.root)
        (built['second'] / fx.MCM_PLIST).write_bytes(plistlib.dumps({'MCMMetadataIdentifier': fx.FIRST_ID}))
        rows, _ = self._run(built['files'] + [str(built['second'] / fx.MCM_PLIST)])
        self.assertEqual(rows['second hello']['App Group ID'], fx.FIRST_ID)
        self.assertNotEqual(rows['first hello']['Conversation Key'], rows['second hello']['Conversation Key'])

    def test_a_received_chatstorage_in_the_message_folder_is_not_read(self):
        built = fx.build(self.root)
        received = built['first'] / 'Message' / 'Media' / fx.CHAT_JID / 'c' / 'd' / 'ChatStorage.sqlite'
        received.parent.mkdir(parents=True)
        shutil.copy(str(built['second'] / 'ChatStorage.sqlite'), str(received))
        rows, source = self._run(built['files'] + [str(received)])
        self.assertEqual((self.raw_rows, len(rows)), (8, 8))
        self.assertNotIn(str(received), source)

    def test_contacts_are_a_source_only_where_they_supplied_a_value(self):
        built = fx.build(self.root)
        _, source = self._run(built['files'])
        self.assertIn(str(built['first'] / 'ContactsV2.sqlite'), source.split('\n'))
        with closing(sqlite3.connect(built['first'] / 'ContactsV2.sqlite')) as con:
            con.execute('DELETE FROM ZWAADDRESSBOOKCONTACT')
            con.commit()
        _, source = self._run(built['files'])
        self.assertNotIn(str(built['first'] / 'ContactsV2.sqlite'), source.split('\n'))

    def test_the_order_of_the_files_does_not_change_the_output(self):
        built = fx.build(self.root)
        self.assertEqual(self._run(built['files']), self._run(list(reversed(built['files']))))

    def test_the_metadata_plist_path_pattern(self):
        pattern = next(p for p in parser.__artifacts_v2__['whatsAppMessages']['paths'] if fx.MCM_PLIST in p)
        path = f'/x/{fx.APP_GROUP}/{fx.FIRST_UUID}/{fx.MCM_PLIST}'
        self.assertTrue(fnmatch.fnmatch(path, pattern))
        self.assertFalse(fnmatch.fnmatch(path.replace('/AppGroup/', '/AppGroup.decoy/'), pattern))

    @staticmethod
    def _set_media(db, stored):
        with closing(sqlite3.connect(db)) as con:
            con.execute('UPDATE ZWAMEDIAITEM SET ZMEDIALOCALPATH = ?', (stored,))
            con.commit()

    def test_a_stored_path_leading_out_of_the_container_is_not_followed(self):
        built = fx.build(self.root)
        self._set_media(built['second'] / 'ChatStorage.sqlite', f'../../{fx.FIRST_UUID}/Message/{fx.MEDIA}')
        rows, _ = self._run(built['files'])
        self.assertEqual(rows['second reply']['Attachment File'], '')
        # also when it is the only database read, where a missing file is otherwise looked up anywhere
        rows, _ = self._run([f for f in built['files'] if f != str(built['first'] / 'ChatStorage.sqlite')])
        self.assertEqual(rows['second reply']['Attachment File'], '')

    def test_a_plist_is_listed_once_as_a_source(self):
        built = fx.build(self.root)
        nested = built['first'] / 'Sub' / 'ChatStorage.sqlite'
        nested.parent.mkdir()
        shutil.copy(str(built['first'] / 'ChatStorage.sqlite'), str(nested))
        _, source = self._run(built['files'] + [str(nested)])
        self.assertEqual(source.split('\n').count(str(built['first'] / fx.MCM_PLIST)), 1)

    def test_a_stored_path_with_a_leading_message_folder_is_read_the_same_way(self):
        built = fx.build(self.root)
        with closing(sqlite3.connect(built['first'] / 'ChatStorage.sqlite')) as con:
            con.execute('UPDATE ZWAMEDIAITEM SET ZMEDIALOCALPATH = ?, ZXMPPTHUMBPATH = ?',
                        (f'Message/{fx.MEDIA}', fx.MEDIA))
            con.commit()
        rows, _ = self._run(built['files'])
        media = built['first'] / 'Message' / pathlib.Path(*fx.MEDIA.split('/'))
        self.assertEqual((rows['first reply']['Attachment File'], rows['first reply']['Thumb']),
                         (f'media:{media}', f'media:{media}'))
        self._set_media(built['first'] / 'ChatStorage.sqlite', f'Message/../../{fx.SECOND_UUID}/Message/{fx.MEDIA}')
        rows, _ = self._run(built['files'])
        self.assertEqual(rows['first reply']['Attachment File'], '')

    def test_a_file_name_differing_only_in_case_is_not_attached(self):
        built = fx.build(self.root)
        self._set_media(built['first'] / 'ChatStorage.sqlite', fx.MEDIA.replace('photo.jpg', 'PHOTO.JPG'))
        rows, _ = self._run(built['files'])
        self.assertEqual(rows['first reply']['Attachment File'], '')

    def test_databases_below_the_container_folder(self):
        built = fx.build(self.root)
        files = []
        for key in ('first', 'second'):
            moved = built[key] / 'Accounts' / 'ChatStorage.sqlite'
            moved.parent.mkdir()
            shutil.move(str(built[key] / 'ChatStorage.sqlite'), str(moved))
        files = [f.replace(f'{os.sep}ChatStorage.sqlite', f'{os.sep}Accounts{os.sep}ChatStorage.sqlite')
                 for f in built['files']]
        rows, _ = self._run(files)
        self.assertEqual(rows['first hello']['App Group ID'], fx.FIRST_ID)   # the plist of the container
        self.assertEqual(rows['first hello']['Conversation Key'], f'{fx.FIRST_UUID}/Accounts/{fx.CHAT_JID}')
        self.assertEqual(rows['second hello']['Conversation Key'], f'{fx.SECOND_UUID}/Accounts/{fx.CHAT_JID}')
        # the file sits in the container's own Message folder, not beside the database
        self.assertEqual(rows['first reply']['Attachment File'], '')

    def test_two_databases_in_one_container_take_media_from_beside_themselves(self):
        built = fx.build(self.root)
        account = built['first'] / 'Accounts' / 'A'
        account.mkdir(parents=True)
        shutil.copy(str(built['second'] / 'ChatStorage.sqlite'), str(account / 'ChatStorage.sqlite'))
        own = account / 'Message' / pathlib.Path(*fx.MEDIA.split('/'))
        own.parent.mkdir(parents=True)
        own.write_bytes(b'account file')
        root_media = built['first'] / 'Message' / pathlib.Path(*fx.MEDIA.split('/'))
        files = [f for f in built['files'] if f != str(built['second'] / 'ChatStorage.sqlite')]
        rows, _ = self._run(files + [str(account / 'ChatStorage.sqlite'), str(own)])
        self.assertEqual(rows['first reply']['Attachment File'], f'media:{root_media}')
        self.assertEqual(rows['second reply']['Attachment File'], f'media:{own}')
        # without its own file, the account database does not take the root's
        rows, _ = self._run(files + [str(account / 'ChatStorage.sqlite')])
        self.assertEqual(rows['second reply']['Attachment File'], '')

    def test_a_folder_named_group_below_the_container_is_not_an_app_group(self):
        built = fx.build(self.root)
        moved = built['second'] / 'group.decoy.example' / 'ChatStorage.sqlite'
        moved.parent.mkdir()
        shutil.move(str(built['second'] / 'ChatStorage.sqlite'), str(moved))
        files = [str(moved) if f == str(built['second'] / 'ChatStorage.sqlite') else f for f in built['files']]
        rows, _ = self._run(files)
        self.assertEqual(rows['second hello']['App Group ID'], '')
        self.assertEqual(rows['second hello']['Conversation Key'],
                         f'{fx.SECOND_UUID}/group.decoy.example/{fx.CHAT_JID}')

    def test_a_chatstorage_without_messages_is_not_read(self):
        built = fx.build(self.root)
        stray = built['first'] / 'Other' / 'ChatStorage.sqlite'   # outside Message: only its tables exclude it
        stray.parent.mkdir(parents=True)
        with closing(sqlite3.connect(stray)) as con:
            con.execute('CREATE TABLE OTHER (A)')
        files = [f for f in built['files'] if f != str(built['first'] / 'ChatStorage.sqlite')] + [str(stray)]
        rows, source = self._run(files)
        self.assertNotIn(str(stray), source)
        self.assertEqual((self.raw_rows, len(rows)), (4, 4))

    def test_rows_without_a_chat_id_stay_within_their_database(self):
        built = fx.build(self.root)
        for key in ('first', 'second'):
            with closing(sqlite3.connect(built[key] / 'ChatStorage.sqlite')) as con:
                con.execute("UPDATE ZWACHATSESSION SET ZCONTACTJID = NULL WHERE Z_PK = 1")
                con.execute("UPDATE ZWAMESSAGE SET ZCHATSESSION = NULL WHERE Z_PK = 3")
                con.commit()
        rows, _ = self._run(built['files'])
        self.assertEqual(rows['first hello']['Chat ID'], None)
        self.assertEqual(rows['first hello']['Conversation Key'], f'{fx.FIRST_UUID}/chat session 1')
        self.assertEqual(rows['second hello']['Conversation Key'], f'{fx.SECOND_UUID}/chat session 1')
        calls = sorted(row['Conversation Key'] for row in rows.values() if row['Message Type (as stored)'] == 59)
        self.assertEqual(calls, [f'{fx.FIRST_UUID}/', f'{fx.SECOND_UUID}/'])

    def test_lid_is_a_source_only_where_it_supplied_a_value(self):
        folder = self.root / fx.APP_GROUP / fx.FIRST_UUID
        for mode, listed in (('account', True), ('empty', False)):
            with self.subTest(mode=mode):
                shutil.rmtree(folder, ignore_errors=True)
                synthetic_whatsapp_lid.build(folder, mode)
                files = [str(folder / name) for name in ('ChatStorage.sqlite', 'ContactsV2.sqlite', 'LID.sqlite')]
                _, source = self._run(files)
                self.assertEqual(str(folder / 'LID.sqlite') in source.split('\n'), listed)

    def test_folders_of_the_examiner_named_like_a_container_are_not_taken_for_one(self):
        """With the real Context, a run whose report folder is under .../Containers/Shared/AppGroup/<name>/."""
        plain = self._run(fx.build(self.root / 'plain')['files'])[0]
        report = self.root / 'mobile' / 'Containers' / 'Shared' / 'AppGroup' / 'group.examiner.example' / 'report'
        built = fx.build(report / 'data')
        photos = []
        for key in ('first', 'second'):
            photo = built[key] / 'Media' / 'Profile' / '5550002-1.jpg'
            photo.parent.mkdir(parents=True)
            photo.write_bytes(b'synthetic')
            photos.append(str(photo))
        received = built['first'] / 'Message' / 'Media' / fx.CHAT_JID / 'c' / 'd' / 'ChatStorage.sqlite'
        received.parent.mkdir(parents=True)
        shutil.copy(str(built['second'] / 'ChatStorage.sqlite'), str(received))
        files = built['files'] + [str(received)]
        with mock.patch.object(Context, '_data_folder', str(report / 'data')), \
                mock.patch.object(Context, '_output_folder_base', str(report)):
            self.rel = Context.get_relative_path
            rows, source = self._run(files)
            context = SimpleNamespace(get_files_found=lambda: files + photos, get_relative_path=self.rel)
            with mock.patch.object(parser, 'check_in_media', side_effect=lambda path, name='': path):
                _, photo_rows, _ = parser.whatsAppProfilePhotos.__wrapped__(context)
        self.assertEqual(self.raw_rows, 8)
        self.assertNotIn(str(received), source.split('\n'))
        self.assertIn(str(built['first'] / fx.MCM_PLIST), source.split('\n'))
        for column in ('App Group ID', 'Conversation Key'):
            self.assertEqual({key: row[column] for key, row in rows.items()},
                             {key: row[column] for key, row in plain.items()})
        # the same user and picture id in both containers: grouped as one container, one would be dropped
        self.assertEqual(sorted(row[3] for row in photo_rows), sorted(photos))

    def test_an_input_that_starts_at_the_app_group_folder_is_read(self):
        built = fx.build(self.root)
        self.rel = lambda path: os.path.relpath(path, self.root / fx.APP_GROUP)
        rows, _ = self._run(built['files'])
        self.assertEqual((self.raw_rows, len(rows)), (8, 8))
        self.assertEqual(rows['first hello']['App Group ID'], fx.FIRST_ID)
        self.assertEqual(rows['second hello']['Conversation Key'], f'{fx.SECOND_UUID}/{fx.CHAT_JID}')

    def test_unknown_layout_is_refused(self):
        with self.assertRaises(ValueError):
            fx.build(self.root, 'other')


if __name__ == '__main__':
    unittest.main()
