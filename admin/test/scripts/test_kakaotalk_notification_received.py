"""KakaoTalk notification extension received messages: rows from made-up stores.

Table and column names follow the client's stores. Every value is invented.
"""
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import kakaoTalk as mod

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/AAAA'
APP = 'private/var/mobile/Containers/Data/Application/BBBB/Library/PrivateDocuments/'
NSE = ('CREATE TABLE NSEReceivedMessage (id INTEGER PRIMARY KEY AUTOINCREMENT, receiverID INTEGER, '
       'chatID INTEGER, logID INTEGER, messageType INTEGER, receivedAt DOUBLE)')


class NotificationReceivedTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def db(self, rel, statements):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        for sql, args in statements:
            con.execute(sql, args)
        con.commit()
        con.close()
        return str(path)

    def nse(self, group=GROUP, rows=((1, 10, 500, 1, 1700000000.5),)):
        return self.db(group + '/Library/NSEShared/NSEShared.sqlite',
                       [(NSE, ())] + [('INSERT INTO NSEReceivedMessage (receiverID, chatID, logID, messageType, '
                                       'receivedAt) VALUES (?, ?, ?, ?, ?)', r) for r in rows])

    def metadata(self, identifier, group=GROUP):
        path = self.root / group / '.com.apple.mobile_container_manager.metadata.plist'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(plistlib.dumps({'MCMMetadataIdentifier': identifier}))
        return str(path)

    def talk_store(self, app=APP, name='Room'):
        return self.db(app + 'Talk.sqlite',
                       [('CREATE TABLE ZCHAT (ZID INTEGER, ZROOMNAME TEXT, ZTYPE INTEGER)', ()),
                        ('CREATE TABLE ZUSER (ZID INTEGER, ZNAME TEXT, ZNICKNAME TEXT)', ()),
                        ('INSERT INTO ZCHAT VALUES (10, ?, 0)', (name,))])

    @staticmethod
    def run_artifact(files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return mod.kakaoTalkNotificationReceived.__wrapped__(context)

    def test_rows_and_chat_names(self):
        files = [self.nse(rows=((1, 10, 500, 1, 1700000100.0), (1, 11, 400, 1, 1700000000.5))),
                 self.metadata('group.com.iwilab.KakaoTalk'), self.talk_store()]
        headers, rows, source = self.run_artifact(files)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual([r[0].timestamp() for r in rows], [1700000000.5, 1700000100.0])
        self.assertEqual(rows[1][1:], ('Room', '10', '500', 1, 1, 'Live', '', '', files[0]))
        self.assertEqual(rows[0][1], '', 'no chat row for chat 11')
        self.assertEqual(source, files[0])

    def test_rows_the_log_removed_are_recovered_from_the_main_file(self):
        work = self.root / 'work.sqlite'
        con = sqlite3.connect(work)
        con.execute('PRAGMA journal_mode=WAL')
        con.execute('PRAGMA wal_autocheckpoint=0')
        con.execute(NSE)
        con.executemany('INSERT INTO NSEReceivedMessage (receiverID, chatID, logID, messageType, receivedAt) '
                        'VALUES (1, 10, ?, 1, ?)', [(500, 1700000000.0), (501, 1700000001.0)])
        con.commit()
        con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        con.execute('DELETE FROM NSEReceivedMessage WHERE logID = 501')
        con.commit()
        target = self.root / GROUP / 'Library/NSEShared/NSEShared.sqlite'
        target.parent.mkdir(parents=True)
        for suffix in ('', '-wal', '-shm'):
            shutil.copyfile(str(work) + suffix, str(target) + suffix)
        con.close()
        _, rows, _ = self.run_artifact([str(target), str(target) + '-wal', str(target) + '-shm',
                                        self.metadata('group.com.iwilab.KakaoTalk')])
        self.assertEqual([(r[3], r[6], r[7]) for r in rows], [('500', 'Live', ''), ('501', 'Recovered', 'WAL diff')])
        self.assertTrue(rows[1][8].startswith(str(target)), 'Recovery Location names the store')
        self.assertEqual(rows[1][9], str(target))

    def test_container_identity(self):
        other = 'private/var/mobile/Containers/Shared/AppGroup/CCCC'
        files = [self.nse(), self.metadata('group.com.example.other'),
                 self.nse(group=other, rows=((2, 20, 600, 1, 1700000200.0),))]
        _, rows, source = self.run_artifact(files)
        self.assertEqual([r[3] for r in rows], ['600'], 'another app group is skipped; no metadata is read')
        self.assertEqual(source, files[2])

    def test_bad_time_and_damaged_store_leave_other_rows(self):
        other = 'private/var/mobile/Containers/Shared/AppGroup/DDDD'
        damaged = self.root / other / 'Library/NSEShared/NSEShared.sqlite'
        damaged.parent.mkdir(parents=True)
        damaged.write_bytes(b'not a database' * 100)
        files = [self.nse(rows=((1, 10, 500, 1, 1e300), (1, 10, 501, 1, None))), str(damaged)]
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(sorted((r[0], r[3]) for r in rows), [('', '500'), ('', '501')])

    def test_a_chat_named_differently_by_two_talk_copies_is_left_unnamed(self):
        other = 'private/var/mobile/Containers/Data/Application/{}/Library/PrivateDocuments/'
        base = [self.nse(), self.metadata('group.com.iwilab.KakaoTalk'), self.talk_store()]
        _, rows, _ = self.run_artifact(base + [self.talk_store(app=other.format('EEEE'), name='Room')])
        self.assertEqual(rows[0][1], 'Room', 'two copies that agree keep the name')
        _, rows, _ = self.run_artifact(base + [self.talk_store(app=other.format('FFFF'), name='Other room')])
        self.assertEqual(rows[0][1], '')

    def test_a_failed_read_with_the_log_labels_nothing_recovered(self):
        files = [self.nse(), self.metadata('group.com.iwilab.KakaoTalk')]
        with mock.patch.object(mod, '_live_rows', return_value=None):
            _, rows, source = self.run_artifact(files)
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
