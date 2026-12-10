"""freenet Mail iOS: rows from made-up stores.

Table and column names follow the client's Core Data store. Every value is invented.
"""
import plistlib
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import freenetMail as mod

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/AAAA'
APP = 'private/var/mobile/Containers/Data/Application/BBBB'
SCHEMA = (
    'CREATE TABLE Z_PRIMARYKEY (Z_ENT INTEGER PRIMARY KEY, Z_NAME VARCHAR, Z_SUPER INTEGER, Z_MAX INTEGER)',
    'CREATE TABLE ZFOLDER (Z_PK INTEGER PRIMARY KEY, ZTITLE VARCHAR, ZISINBOXFOLDER INTEGER, '
    'ZISSENTFOLDER INTEGER, ZISDRAFTSFOLDER INTEGER, ZISOUTBOXFOLDER INTEGER, ZISTRASHFOLDER INTEGER, '
    'ZISSPAMFOLDER INTEGER, ZISVIRUSFOLDER INTEGER)',
    'CREATE TABLE ZMAILORADRECORD (Z_PK INTEGER PRIMARY KEY, Z_ENT INTEGER, ZDATE TIMESTAMP, ZFOLDER INTEGER, '
    'ZACCOUNTID VARCHAR, ZSUBJECT VARCHAR, ZPREVIEW VARCHAR, ZBODY VARCHAR, ZISHTML INTEGER, ZISSEEN INTEGER, '
    'ZHASATTACHMENT INTEGER, ZISANSWERED INTEGER, ZISFORWARDED INTEGER, ZISDRAFT INTEGER, ZUNIQUEID VARCHAR)',
    'CREATE TABLE ZEMAILADDRESS (Z_PK INTEGER PRIMARY KEY, ZEMAIL VARCHAR, ZFULLNAME VARCHAR, ZREALNAME VARCHAR, '
    'ZSENDERPARENTMAIL INTEGER, ZRECIPIENTPARENTMAIL INTEGER, ZCCRECIPIENTPARENTMAIL INTEGER, '
    'ZBCCRECIPIENTPARENTMAIL INTEGER, Z_FOK_RECIPIENTPARENTMAIL INTEGER, Z_FOK_CCRECIPIENTPARENTMAIL INTEGER, '
    'Z_FOK_BCCRECIPIENTPARENTMAIL INTEGER)',
    'CREATE TABLE ZATTACHMENT (Z_PK INTEGER PRIMARY KEY, ZMAIL INTEGER, ZATTACHMENTID VARCHAR, ZNAME VARCHAR, '
    'ZMIMETYPE VARCHAR, ZSIZE INTEGER, ZINDEX INTEGER)',
    'CREATE TABLE ZCONTACT (Z_PK INTEGER PRIMARY KEY, ZDISPLAYNAME VARCHAR, ZFIRSTNAME VARCHAR, '
    'ZMIDDLENAME VARCHAR, ZLASTNAME VARCHAR, ZNICKNAME VARCHAR, ZJOBCOMPANY VARCHAR, ZJOBPOSITION VARCHAR, '
    'ZBIRTHDAY VARCHAR, ZANNIVERSARY VARCHAR, ZNOTES VARCHAR)',
    'CREATE TABLE ZCONTACTMAIL (Z_PK INTEGER PRIMARY KEY, ZCONTACT INTEGER, ZENTRYTYPE VARCHAR, ZEMAILADDRESS VARCHAR)',
    'CREATE TABLE ZCONTACTPHONE (Z_PK INTEGER PRIMARY KEY, ZCONTACT INTEGER, ZENTRYTYPE VARCHAR, ZPHONENUMBER VARCHAR)',
    'CREATE TABLE ZCONTACTADDRESS (Z_PK INTEGER PRIMARY KEY, ZCONTACT INTEGER, ZENTRYTYPE VARCHAR, ZSTREET VARCHAR, '
    'ZPOSTCODE VARCHAR, ZTOWN VARCHAR, ZSTATE VARCHAR, ZCOUNTRY VARCHAR)',
    'CREATE TABLE ZCONTACTWEBPAGE (Z_PK INTEGER PRIMARY KEY, ZCONTACT INTEGER, ZENTRYTYPE VARCHAR, ZURL VARCHAR)',
)
ENTITIES = ['Account', 'Attachment', 'Folder', 'MailOrAdRecord', 'InboxAdRecord', 'MailRecord']


def populate(con, mails=((1, 'id-1', 700000000),)):
    for statement in SCHEMA:
        con.execute(statement)
    con.executemany('INSERT INTO Z_PRIMARYKEY (Z_ENT, Z_NAME) VALUES (?, ?)', enumerate(ENTITIES, 1))
    con.execute("INSERT INTO ZFOLDER VALUES (1, 'Posteingang', 1, 0, 0, 0, 0, 0, 0)")
    for pk, unique_id, date in mails:
        con.execute('INSERT INTO ZMAILORADRECORD VALUES (?, 6, ?, 1, ?, ?, ?, ?, 1, 1, 1, 0, 0, 0, ?)',
                    (pk, date, 'acct-a', f'subject {pk}', 'preview', '<p>body</p>', unique_id))
        con.executemany('INSERT INTO ZEMAILADDRESS (ZEMAIL, ZFULLNAME, ZREALNAME, ZSENDERPARENTMAIL, '
                        'ZRECIPIENTPARENTMAIL, ZCCRECIPIENTPARENTMAIL, Z_FOK_RECIPIENTPARENTMAIL) '
                        'VALUES (?, ?, ?, ?, ?, ?, ?)',
                        [('s@example.test', 'Sender <s@example.test>', 'Sender', pk, None, None, None),
                         ('b@example.test', 'B <b@example.test>', 'B', None, pk, None, 2),
                         ('a@example.test', 'A <a@example.test>', 'A', None, pk, None, 1),
                         ('c@example.test', 'C <c@example.test>', 'C', None, None, pk, 1)])


class FreenetMailTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def store(self, group=GROUP, **kwargs):
        path = self.root / group / 'mail.sqlite'
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        populate(con, **kwargs)
        con.commit()
        con.close()
        return str(path)

    def metadata(self, identifier, container=GROUP):
        path = self.root / container / '.com.apple.mobile_container_manager.metadata.plist'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(plistlib.dumps({'MCMMetadataIdentifier': identifier}))
        return str(path)

    def cached(self, folder, name='photo.jpg', container=APP):
        path = self.root / container / 'Library/Caches/downloads' / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'\xff\xd8\xff\xe0 invented')
        return str(path)

    @staticmethod
    def run_artifact(function, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        with mock.patch.object(mod, 'check_in_media', lambda path, name='': 'media:' + Path(path).name):
            return getattr(mod, function).__wrapped__(context)

    def test_message_fields(self):
        files = [self.store(), self.metadata('group.de.freenet.mail')]
        headers, rows, source = self.run_artifact('freenetMailMessages', files)
        row = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual(row['Date'].timestamp(), 700000000 + 978307200)
        self.assertEqual((row['Folder'], row['Folder Type'], row['Account']), ('Posteingang', 'Inbox', 'acct-a'))
        self.assertEqual((row['From Name'], row['From Email']), ('Sender', 's@example.test'))
        self.assertEqual(row['To'], 'A <a@example.test>, B <b@example.test>', 'To follows Z_FOK order')
        self.assertEqual((row['Cc'], row['Bcc']), ('C <c@example.test>', ''))
        self.assertEqual((row['Seen'], row['Answered'], row['Record Type']), ('Yes', 'No', 'MailRecord'))
        self.assertEqual((row['Record Origin'], row['Recovery Method'], row['Source File']), ('Live', '', files[0]))
        self.assertEqual(source, files[0])

    def test_rows_the_log_removed_are_recovered(self):
        work = self.root / 'work.sqlite'
        con = sqlite3.connect(work)
        con.execute('PRAGMA journal_mode=WAL')
        con.execute('PRAGMA wal_autocheckpoint=0')
        populate(con, mails=((1, 'id-1', 700000000), (2, 'id-2', 700000100)))
        con.commit()
        con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        con.execute('DELETE FROM ZMAILORADRECORD WHERE Z_PK = 2')
        con.execute('DELETE FROM ZFOLDER')
        con.commit()
        target = self.root / GROUP / 'mail.sqlite'
        target.parent.mkdir(parents=True)
        for suffix in ('', '-wal', '-shm'):
            shutil.copyfile(str(work) + suffix, str(target) + suffix)
        con.close()
        _, rows, _ = self.run_artifact('freenetMailMessages', [str(target), str(target) + '-wal',
                                                               str(target) + '-shm'])
        self.assertEqual([(r[20], r[21], r[22]) for r in rows],
                         [('id-1', 'Live', ''), ('id-2', 'Recovered', 'WAL diff')])
        self.assertEqual((rows[0][2], rows[1][2]), ('', 'Posteingang'), 'each row reads its own view')

    def test_container_identity(self):
        other = 'private/var/mobile/Containers/Shared/AppGroup/CCCC'
        files = [self.store(), self.metadata('group.example.other'), self.store(group=other)]
        _, rows, source = self.run_artifact('freenetMailMessages', files)
        self.assertEqual((len(rows), source), (1, files[2]), 'no metadata: read by its entities')
        bare = self.store(group='private/var/mobile/Containers/Shared/AppGroup/DDDD')
        con = sqlite3.connect(bare)
        con.execute("UPDATE Z_PRIMARYKEY SET Z_NAME = 'Other' || Z_ENT")
        con.commit()
        con.close()
        _, rows, _ = self.run_artifact('freenetMailMessages', [bare])
        self.assertEqual(rows, [], 'a mail.sqlite without the entities is not read')

    def test_attachments_link_by_recorded_id(self):
        db = self.store()
        con = sqlite3.connect(db)
        con.executemany('INSERT INTO ZATTACHMENT VALUES (?, 1, ?, ?, ?, ?, ?)',
                        [(1, 'mail:acct-a:INBOX:1:0', 'photo.jpg', 'image/jpeg', 10, 0),
                         (2, 'mail:acct-a:INBOX:1:1', 'other.jpg', 'image/jpeg', 20, 1)])
        con.commit()
        con.close()
        files = [db, self.metadata('group.de.freenet.mail'), self.metadata('de.freenet.mail2', APP),
                 self.cached('mail_acct-a_INBOX_1_0'), self.cached('mail_acct-a_INBOX_9_0', 'left.pdf'),
                 self.cached('mail_acct-a_INBOX_1_1', 'other.jpg',
                             'private/var/mobile/Containers/Data/Application/EEEE'),
                 self.cached('unrelated', 'x.jpg', 'private/var/mobile/Containers/Data/Application/EEEE')]
        _, rows, _ = self.run_artifact('freenetMailAttachments', files)
        by_name = {r[2]: r for r in rows}
        self.assertEqual(by_name['photo.jpg'][1], 'media:photo.jpg')
        self.assertEqual(by_name['other.jpg'][1], 'media:other.jpg',
                         'a recorded id links in a container with no metadata')
        self.assertEqual((by_name['left.pdf'][6], by_name['left.pdf'][8]),
                         ('mail_acct-a_INBOX_9_0', 'Cached file only'))
        self.assertNotIn('x.jpg', by_name, 'an unmatched folder outside the client\'s container is ignored')
        self.assertEqual(by_name['photo.jpg'][5], 'subject 1')

    def attachments(self, *rows):
        db = self.store()
        con = sqlite3.connect(db)
        con.executemany('INSERT INTO ZATTACHMENT VALUES (?, 1, ?, ?, ?, ?, ?)', rows)
        con.commit()
        con.close()
        return db

    def test_mail_rows_carry_their_attachments(self):
        db = self.attachments((1, 'mail:acct-a:INBOX:1:0', 'photo.jpg', 'image/jpeg', 10, 0),
                              (2, 'mail:acct-a:INBOX:1:1', 'second.jpg', 'image/jpeg', 20, 1))
        files = [db, self.metadata('group.de.freenet.mail'), self.metadata('de.freenet.mail2', APP),
                 self.cached('mail_acct-a_INBOX_1_0'), self.cached('mail_acct-a_INBOX_1_1', 'second.jpg')]
        headers, rows, _ = self.run_artifact('freenetMailMessages', files)
        column = [h[0] if isinstance(h, tuple) else h for h in headers].index('Attachments')
        self.assertEqual(rows[0][column], ['media:photo.jpg', 'media:second.jpg'])

    def test_folder_kept_as_recorded_on_directory_input(self):
        db = self.attachments((1, 'mail:acct-a:INBOX:1:0', 'photo.jpg', 'image/jpeg', 10, 0))
        folder = 'mail' + chr(58) + 'acct-a' + chr(58) + 'INBOX' + chr(58) + '1' + chr(58) + '0'
        files = [db, self.metadata('de.freenet.mail2', APP), self.cached(folder)]
        _, rows, _ = self.run_artifact('freenetMailAttachments', files)
        self.assertEqual([(r[1], r[8]) for r in rows], [('media:photo.jpg', 'Live')],
                         'a folder name as recorded links and is not also an orphan')

    def test_foreign_and_ambiguous_containers(self):
        db = self.attachments((1, 'mail:acct-a:INBOX:1:0', 'photo.jpg', 'image/jpeg', 10, 0),
                              (2, 'mail:acct-a:INBOX:1:1', 'other.jpg', 'image/jpeg', 20, 1))
        foreign = 'private/var/mobile/Containers/Data/Application/FFFF'
        one, two = (f'private/var/mobile/Containers/Data/Application/{c}' for c in ('G1', 'G2'))
        files = [db, self.metadata('de.freenet.mail2', APP), self.metadata('com.example.other', foreign),
                 self.metadata('de.freenet.mail2', one), self.metadata('de.freenet.mail2', two),
                 self.cached('mail_acct-a_INBOX_1_0', 'photo.jpg', foreign),
                 self.cached('mail_acct-a_INBOX_1_1', 'other.jpg', one),
                 self.cached('mail_acct-a_INBOX_1_1', 'other.jpg', two)]
        _, rows, _ = self.run_artifact('freenetMailAttachments', files)
        self.assertEqual(sorted((r[2], r[1], r[8]) for r in rows),
                         [('other.jpg', '', 'Live'), ('photo.jpg', '', 'Live')],
                         'another app\'s file is neither linked nor reported, and two candidates link none')

    def test_distant_future_stays_blank(self):
        with mock.patch.object(mod, 'convert_cocoa_core_data_ts_to_utc', return_value=''):
            self.assertEqual(getattr(mod, '_date')(64092211200), '')

    def test_epoch_date_and_failed_read(self):
        db = self.store(mails=((1, 'id-1', -978307200), (2, 'id-2', None)))
        _, rows, _ = self.run_artifact('freenetMailMessages', [db])
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][0].timestamp(), 0)
        with mock.patch.object(mod, 'logfunc') as log:
            self.assertIsNone(getattr(mod, '_rows')(db, 'SELECT ZMISSING FROM ZFOLDER'))
        self.assertIn('ZFOLDER', log.call_args[0][0])

    def test_contacts(self):
        db = self.store()
        con = sqlite3.connect(db)
        con.execute("INSERT INTO ZCONTACT (Z_PK, ZDISPLAYNAME, ZFIRSTNAME, ZLASTNAME) VALUES (1, 'D N', 'D', 'N')")
        con.executemany('INSERT INTO ZCONTACTPHONE (ZCONTACT, ZENTRYTYPE, ZPHONENUMBER) VALUES (1, ?, ?)',
                        [('mobile', '0100'), ('work', '0200')])
        con.commit()
        con.close()
        _, rows, _ = self.run_artifact('freenetMailContacts', [db])
        self.assertEqual(rows[0][:4], ('D N', 'D', '', 'N'))
        self.assertEqual(rows[0][6], 'mobile 0100; work 0200')


if __name__ == '__main__':
    unittest.main()
