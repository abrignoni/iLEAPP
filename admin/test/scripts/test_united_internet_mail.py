"""Synthetic tests for the GMX, WEB.DE and 1&1 Mail module. Every value is invented."""
import fnmatch
import inspect
import plistlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import unitedInternetMail as mod  # noqa: E402  pylint: disable=wrong-import-position

METADATA = '.com.apple.mobile_container_manager.metadata.plist'
GROUPS = 'root/private/var/mobile/Containers/Shared/AppGroup'
STORE_ID = 'a' * 64
# 2024-01-01 00:00:00 UTC in Cocoa seconds.
COCOA_2024 = 725760000

SCHEMA = '''
CREATE TABLE ZMAIL (Z_PK INTEGER PRIMARY KEY, ZSORTINGDATE TIMESTAMP, ZFOLDERFULLNAME VARCHAR,
    ZSUBJECT VARCHAR, ZISREAD INTEGER, ZISREPLIED INTEGER, ZISFORWARDED INTEGER,
    ZISFAVORITE INTEGER, {size} ZMAILIDENTIFIER VARCHAR);
CREATE TABLE ZMAILBODY (Z_PK INTEGER PRIMARY KEY, ZMAIL INTEGER, ZPREVIEW VARCHAR, ZTEXT VARCHAR,
    ZHTML VARCHAR);
CREATE TABLE ZMAILCONTACT (Z_PK INTEGER PRIMARY KEY, ZMAIL INTEGER, ZTYPERAW INTEGER,
    ZNAME VARCHAR, ZEMAIL VARCHAR);
CREATE TABLE ZACCOUNTEMAIL (Z_PK INTEGER PRIMARY KEY, ZEMAIL VARCHAR);
CREATE TABLE ZATTACHMENT (Z_PK INTEGER PRIMARY KEY, ZMAIL INTEGER, ZFILENAME VARCHAR,
    ZCONTENTTYPE VARCHAR, ZESTIMATEDSIZE INTEGER, ZISINLINE INTEGER, ZURI VARCHAR);
'''


def _populate(con, with_size):
    size = ', 1234' if with_size else ''
    size_col = ', ZSIZE' if with_size else ''
    con.execute('INSERT INTO ZACCOUNTEMAIL VALUES (1, ?)', ('owner@example.com',))
    con.execute(f'INSERT INTO ZMAIL (Z_PK, ZSORTINGDATE, ZFOLDERFULLNAME, ZSUBJECT, ZISREAD, '
                f'ZISREPLIED, ZISFORWARDED, ZISFAVORITE{size_col}, ZMAILIDENTIFIER) '
                f"VALUES (1, ?, 'INBOX', 'Hello', 1, 0, 0, 0{size}, 'id-1')", (COCOA_2024,))
    con.execute("INSERT INTO ZMAILBODY VALUES (1, 1, 'Hello there', 'Hello there, full text', NULL)")
    contacts = [
        (1, 1, 5, 'Alice', 'alice@example.com'),
        (2, 1, 2, None, 'owner@example.com'),
        (3, 1, 2, 'Bob', 'bob@example.com'),
        (4, 1, 1, 'Carol', 'carol@example.com'),
        (5, 1, 3, None, 'dave@example.com'),
        (6, 1, 4, 'Alice', 'alice@example.com'),
        (7, 1, 0, None, 'none@example.com'),
        (8, None, 5, None, 'unlinked@example.com'),
    ]
    con.executemany('INSERT INTO ZMAILCONTACT VALUES (?, ?, ?, ?, ?)', contacts)
    con.execute("INSERT INTO ZATTACHMENT VALUES (1, 1, 'a.pdf', 'application/pdf', 100, 0, 'id-1/x/1')")


def _write_store(folder, with_size=True, wal_mail=False):
    """Write one store. With wal_mail, a second message exists only in the -wal."""
    store_dir = folder / 'mail' / 'Mails' / STORE_ID
    store_dir.mkdir(parents=True)
    target = store_dir / f'{STORE_ID}.sqlite'
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / 'w.sqlite'
        con = sqlite3.connect(work)
        con.execute('PRAGMA journal_mode=WAL')
        con.execute('PRAGMA wal_autocheckpoint=0')
        con.executescript(SCHEMA.format(size='ZSIZE INTEGER,' if with_size else ''))
        _populate(con, with_size)
        con.commit()
        con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        if wal_mail:
            con.execute("INSERT INTO ZMAIL (Z_PK, ZSORTINGDATE, ZFOLDERFULLNAME, ZSUBJECT, "
                        "ZMAILIDENTIFIER) VALUES (2, ?, 'INBOX', 'Only in the WAL', 'id-2')",
                        (COCOA_2024 + 60,))
            con.commit()
        # Copy while the connection is open, so the -wal is not checkpointed into the file.
        for suffix in ('', '-wal', '-shm'):
            if Path(str(work) + suffix).exists():
                shutil.copyfile(str(work) + suffix, str(target) + suffix)
        con.close()


def _group(root, folder_name, identifier=None, **store):
    folder = Path(root) / GROUPS / folder_name
    folder.mkdir(parents=True)
    if identifier:
        with open(folder / METADATA, 'wb') as handle:
            plistlib.dump({'MCMMetadataIdentifier': identifier}, handle)
    _write_store(folder, **store)
    return folder


class Context:
    def __init__(self, root, name):
        self.root = Path(root).resolve()
        patterns = mod.__artifacts_v2__[name]['paths']
        self.files = [str(p) for p in self.root.rglob('*') if p.is_file()
                      and any(fnmatch.fnmatchcase(p.relative_to(self.root).as_posix(), pat)
                              for pat in patterns)]

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def run(root, name):
    headers, rows, source = inspect.unwrap(getattr(mod, name))(Context(root, name))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    assert all(len(row) == len(names) for row in rows)
    return [dict(zip(names, row)) for row in rows], source


class UnitedInternetMailTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def test_contact_types_map_to_columns(self):
        _group(self.root, 'UUID-GMX', 'group.de.gmx')
        rows, _ = run(self.root, 'unitedInternetMailMessages')
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['App'], 'GMX')
        self.assertEqual(row['Account'], 'owner@example.com')
        self.assertEqual(row['Sender'], 'Alice <alice@example.com>')
        self.assertEqual(row['To'], 'owner@example.com, Bob <bob@example.com>')
        self.assertEqual(row['CC'], 'Carol <carol@example.com>')
        self.assertEqual(row['BCC'], 'dave@example.com')
        self.assertEqual(row['Reply To'], 'Alice <alice@example.com>')
        self.assertNotIn('none@example.com', ' '.join(str(v) for v in row.values()))
        self.assertNotIn('unlinked@example.com', ' '.join(str(v) for v in row.values()))
        self.assertEqual(row['Sorting Date'].isoformat(), '2024-01-01T00:00:00+00:00')
        self.assertEqual(row['Size'], 1234)
        self.assertEqual(row['Body Text'], 'Hello there, full text')

    def test_each_app_group_is_named(self):
        _group(self.root, 'UUID-GMX', 'group.de.gmx')
        _group(self.root, 'UUID-WEB', 'group.de.web.mobilenavigator')
        _group(self.root, 'UUID-1U1', 'group.de.1and1')
        rows, source = run(self.root, 'unitedInternetMailMessages')
        self.assertEqual(sorted(r['App'] for r in rows), ['1&1', 'GMX', 'WEB.DE'])
        self.assertEqual(len(source.split('\n')), 3)

    def test_other_or_unidentified_groups_are_skipped(self):
        _group(self.root, 'UUID-GMX', 'group.de.gmx')
        _group(self.root, 'UUID-DECOY', 'group.com.example.decoy')
        _group(self.root, 'UUID-NOMETA')
        rows, source = run(self.root, 'unitedInternetMailMessages')
        self.assertEqual([r['App'] for r in rows], ['GMX'])
        self.assertIn('UUID-GMX', source)
        self.assertNotIn('UUID-DECOY', source)
        self.assertNotIn('UUID-NOMETA', source)

    def test_backup_layout_names_the_group_folder(self):
        _group(self.root, 'group.de.web.mobilenavigator')
        rows, _ = run(self.root, 'unitedInternetMailMessages')
        self.assertEqual([r['App'] for r in rows], ['WEB.DE'])

    def test_store_without_size_column(self):
        _group(self.root, 'UUID-GMX', 'group.de.gmx', with_size=False)
        rows, _ = run(self.root, 'unitedInternetMailMessages')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Size'], '')

    def test_rows_only_in_the_wal_are_read(self):
        folder = _group(self.root, 'UUID-GMX', 'group.de.gmx', wal_mail=True)
        store = folder / 'mail' / 'Mails' / STORE_ID / f'{STORE_ID}.sqlite'
        main_only = sqlite3.connect(store.resolve().as_uri() + '?immutable=1', uri=True)
        self.assertEqual(main_only.execute('SELECT count(*) FROM ZMAIL').fetchone()[0], 1)
        main_only.close()
        rows, _ = run(self.root, 'unitedInternetMailMessages')
        self.assertEqual(sorted(r['Subject'] for r in rows), ['Hello', 'Only in the WAL'])
        wal_row = [r for r in rows if r['Subject'] == 'Only in the WAL'][0]
        self.assertEqual(wal_row['Preview'], '')
        self.assertEqual(wal_row['Sender'], '')

    def test_attachments_join_their_message(self):
        _group(self.root, 'UUID-GMX', 'group.de.gmx')
        rows, _ = run(self.root, 'unitedInternetMailAttachments')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Message Subject'], 'Hello')
        self.assertEqual(rows[0]['File Name'], 'a.pdf')
        self.assertEqual(rows[0]['Mail Identifier'], 'id-1')


if __name__ == '__main__':
    unittest.main()
