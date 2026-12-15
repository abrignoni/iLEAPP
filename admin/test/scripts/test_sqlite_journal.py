"""How scripts/sqlite_journal.py reads a database that has a pending rollback journal."""
import hashlib
import os
import shutil
import sqlite3
import struct
import tempfile
import unittest
from unittest import mock

from scripts.sqlite_journal import read_sqlite_with_rollback

_LOG = 'scripts.sqlite_journal.logfunc'


def _read_values(db):
    return sorted(row[0] for row in db.execute('SELECT value FROM items'))


def _digest(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _build(path, rows=400):
    db = sqlite3.connect(path)
    db.execute('PRAGMA journal_mode=DELETE')
    db.execute('CREATE TABLE items (id INTEGER PRIMARY KEY, value TEXT)')
    db.executemany('INSERT INTO items (value) VALUES (?)',
                   [(f'old-{n:05}' + 'x' * 200,) for n in range(rows)])
    db.commit()
    return db


def _capture_interrupted_write(db, path, target):
    """Copy the database and its hot journal while a spilled write is open."""
    db.isolation_level = None
    db.execute('PRAGMA cache_size=1')
    db.execute('BEGIN IMMEDIATE')
    db.execute("UPDATE items SET value = 'new-' || id || substr(value, 5)")
    shutil.copyfile(path, target)
    shutil.copyfile(f'{path}-journal', f'{target}-journal')
    db.execute('COMMIT')


class ReadDatabaseWithJournal(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        self.source = os.path.join(self.folder, 'source')
        self.path = os.path.join(self.folder, 'Favicons')
        self.journal = f'{self.path}-journal'

    def test_sound_rollback_is_used_and_evidence_is_unchanged(self):
        db = _build(self.source)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        before = _digest(self.path), _digest(self.journal)
        with mock.patch(_LOG) as log:
            values, journal = read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        self.assertIn('rolled it back', log.call_args.args[0])
        self.assertEqual(journal, self.journal)
        self.assertEqual(len(values), 400)
        self.assertTrue(all(value.startswith('old-') for value in values))
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)
        self.assertEqual(sorted(os.listdir(self.folder)),
                         sorted(['source', 'Favicons', 'Favicons-journal']))

    def test_stale_journal_that_damages_the_database_falls_back_to_as_found(self):
        db = _build(self.source)
        stale = os.path.join(self.folder, 'stale')
        _capture_interrupted_write(db, self.source, stale)
        db.execute('DELETE FROM items WHERE id % 2 = 0')
        db.execute('VACUUM')
        db.execute("INSERT INTO items (value) VALUES ('kept-after-the-journal')")
        db.close()
        shutil.copyfile(self.source, self.path)
        shutil.copyfile(f'{stale}-journal', self.journal)

        probe = os.path.join(self.folder, 'probe')
        shutil.copyfile(self.path, probe)
        shutil.copyfile(self.journal, f'{probe}-journal')
        check = sqlite3.connect(probe)
        try:
            damaged = check.execute('PRAGMA integrity_check(1)').fetchone()[0] != 'ok'
        except sqlite3.DatabaseError:
            damaged = True
        check.close()
        for name in (probe, f'{probe}-journal'):
            if os.path.exists(name):
                os.remove(name)
        self.assertTrue(damaged, 'the fixture must make rollback damage the database')

        before = _digest(self.path), _digest(self.journal)
        with mock.patch(_LOG) as log:
            values, journal = read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        self.assertIn('read as found', log.call_args.args[0])
        self.assertIsNone(journal)
        self.assertIn('kept-after-the-journal', values)
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)

    def test_journal_naming_a_missing_super_journal_is_read_as_found(self):
        db = _build(self.source)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        name = b'/nonexistent/super-journal'
        with open(self.journal, 'ab') as handle:
            handle.write(name + struct.pack('>II', len(name), sum(name)))
            handle.write(bytes.fromhex('d9d505f920a163d7'))
        before = _digest(self.path), _digest(self.journal)
        with mock.patch(_LOG) as log:
            values, journal = read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        self.assertIn('read as found', log.call_args.args[0])
        self.assertIsNone(journal)
        self.assertTrue(any(value.startswith('new-') for value in values))
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)

    def test_reader_error_on_a_sound_rollback_is_raised(self):
        db = _build(self.source)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()

        def fails_on_restored_rows(conn):
            values = _read_values(conn)
            if all(value.startswith('old-') for value in values):
                raise sqlite3.OperationalError('reader failed on the restored rows')
            return values

        before = _digest(self.path), _digest(self.journal)
        with mock.patch(_LOG) as log:
            with self.assertRaisesRegex(sqlite3.OperationalError, 'restored rows'):
                read_sqlite_with_rollback(self.path, fails_on_restored_rows, 'Favicons')
        log.assert_not_called()
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)

    def test_super_journal_named_in_the_journal_is_not_touched(self):
        db = _build(self.source)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        outside = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, outside)
        target = os.path.join(outside, 'unrelated.txt')
        with open(target, 'wb') as handle:
            handle.write(b'not a journal')
        name = target.encode()
        with open(self.journal, 'ab') as handle:
            handle.write(struct.pack('>I', 0) + name + struct.pack('>II', len(name), sum(name)))
            handle.write(bytes.fromhex('d9d505f920a163d7'))
        before = _digest(self.path), _digest(self.journal)
        with mock.patch(_LOG) as log:
            values, journal = read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        self.assertTrue(os.path.exists(target))
        self.assertIn('names a super-journal', log.call_args.args[0])
        self.assertIn('read as found', log.call_args.args[0])
        self.assertIsNone(journal)
        self.assertEqual(len(values), 400)
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)

    def test_neither_copy_sound_is_refused(self):
        db = _build(self.source)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        with open(self.path, 'r+b') as handle:
            handle.seek(4096)
            handle.write(b'\xff' * 8192)
        with open(self.journal, 'r+b') as handle:
            handle.seek(512)
            handle.write(b'\xff' * 4096)
        before = _digest(self.path), _digest(self.journal)
        with self.assertRaisesRegex(sqlite3.DatabaseError, 'neither the rolled-back copy'):
            read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)

    def test_unsound_file_with_a_super_journal_names_the_skipped_playback(self):
        db = _build(self.source)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        with open(self.path, 'r+b') as handle:
            handle.seek(4096)
            handle.write(b'\xff' * 8192)
        name = os.path.join(tempfile.gettempdir(), 'no-such-super-journal').encode()
        with open(self.journal, 'ab') as handle:
            handle.write(struct.pack('>I', 0) + name + struct.pack('>II', len(name), sum(name)))
            handle.write(bytes.fromhex('d9d505f920a163d7'))
        before = _digest(self.path), _digest(self.journal)
        with self.assertRaisesRegex(sqlite3.DatabaseError, 'names a super-journal, so it was not '
                                    'played back'):
            read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        self.assertEqual((_digest(self.path), _digest(self.journal)), before)

    def test_database_without_a_journal_is_read_in_place(self):
        _build(self.path, rows=3).close()
        with mock.patch(_LOG) as log:
            values, journal = read_sqlite_with_rollback(self.path, _read_values, 'Favicons')
        log.assert_not_called()
        self.assertIsNone(journal)
        self.assertEqual(len(values), 3)
        self.assertEqual(sorted(os.listdir(self.folder)), ['Favicons'])

    def test_other_read_errors_are_raised(self):
        _build(self.path, rows=3).close()
        with self.assertRaisesRegex(sqlite3.OperationalError, 'no such table'):
            read_sqlite_with_rollback(self.path, lambda db: db.execute('SELECT * FROM missing').fetchall(),
                                      'Favicons')


if __name__ == '__main__':
    unittest.main()
