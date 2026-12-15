"""Read a SQLite database that may have a hot rollback journal beside it.

A database left mid-write when the device was imaged keeps a rollback journal
(<database>-journal) that SQLite treats as hot. SQLite must roll that journal
back before it can read, which writes to the database, so a read-only open
(open_sqlite_db_readonly) fails at the first query with SQLITE_READONLY_ROLLBACK
("attempt to write a readonly database").

read_sqlite_with_rollback() reads such a database without writing to the
evidence. The database and its journal are copied to a temporary folder and
SQLite rolls the copy back there. A stale journal can damage a sound database,
so the rolled-back copy is used only if it passes SQLite's integrity check;
otherwise the file as found is used if it passes, and the read is refused if
neither does. The run log says which state was read. An error the reader
raises on a sound rolled-back copy is passed to the caller, not taken as a
reason to read the file as found.

A journal can end with the path of a super-journal (a multi-database commit),
and SQLite opens and can delete that file while it rolls the journal back,
wherever it is. A journal that names one is never played back here: the file
as found is read instead, and the run log says so.

A rolled-back read shows the database with the journal's pages restored. That
is the state before the unfinished write only when the journal belongs to the
file's last write. It is not the file as found, so this is opt-in: modules call
it where that is what they report.

Keep this file identical in iLEAPP, ALEAPP, RLEAPP, VLEAPP and DLEAPP.
"""

import filecmp
import os
import shutil
import sqlite3
import struct
import tempfile

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly

# https://www.sqlite.org/rescode.html#readonly_rollback
SQLITE_READONLY_ROLLBACK = 776

# aJournalMagic in SQLite's src/pager.c, which readSuperJournal() checks.
_JOURNAL_MAGIC = bytes.fromhex('d9d505f920a163d7')


class UnsoundDatabaseError(sqlite3.DatabaseError):
    """Neither the rolled-back copy nor the file as found passed the integrity check."""


def needs_rollback(error, journal):
    """True for SQLITE_READONLY_ROLLBACK with a non-empty journal beside the database.

    sqlite3.Error carries sqlite_errorcode from Python 3.11; before that the
    message is the only sign.
    """
    code = getattr(error, 'sqlite_errorcode', None)
    matches = code == SQLITE_READONLY_ROLLBACK if code is not None else 'readonly' in str(error)
    return matches and os.path.isfile(journal) and os.path.getsize(journal) > 0


def integrity_ok(db):
    """True when SQLite's integrity check passes on an open database."""
    try:
        row = db.execute('PRAGMA integrity_check(1)').fetchone()
    except sqlite3.DatabaseError:
        return False
    return bool(row) and row[0] == 'ok'


def names_super_journal(journal):
    """True when the journal ends with a super-journal name SQLite would read.

    The checks follow readSuperJournal() in SQLite's src/pager.c (version-3.50.4,
    https://github.com/sqlite/sqlite/blob/8ed5e7365e6f12f427910188bbf6b254daad2ef6/src/pager.c#L1297-L1336):
    the last 16 bytes are the name's length and checksum as big-endian 32-bit
    values and the journal magic, and the name sits before them. Its limit on the
    name's length is left out, and the checksum is accepted with the name's bytes
    read as signed or unsigned, so this says yes wherever SQLite might.
    """
    size = os.path.getsize(journal)
    if size < 16:
        return False
    with open(journal, 'rb') as handle:
        handle.seek(size - 16)
        length, checksum = struct.unpack('>II', handle.read(8))
        if handle.read(8) != _JOURNAL_MAGIC or length == 0 or length > size - 16:
            return False
        handle.seek(size - 16 - length)
        name = handle.read(length)
    unsigned = sum(name) % 2 ** 32
    signed = sum(b - 256 if b > 127 else b for b in name) % 2 ** 32
    return checksum in (unsigned, signed)


def _read_rolled_back(copy, path, reader):
    """(True, reader(db)) when SQLite restored pages to the copy and the result is sound.

    The integrity check is the copy's first read, so SQLite rolls the journal back
    there. SQLite can delete a journal it decides not to play back, so a rollback is
    established by the copy's bytes differing from the evidence file. Only then is
    reader called, and its errors reach the caller.
    """
    db = sqlite3.connect(copy)
    try:
        if not integrity_ok(db) or filecmp.cmp(copy, path, shallow=False):
            return False, None
        return True, reader(db)
    finally:
        db.close()


def read_sqlite_with_rollback(path, reader, label):
    """(reader(db), the journal path if one was rolled back) for the database at path.

    reader is called with an open sqlite3 connection and its return value is
    passed back; the connection is closed afterwards, so reader must return
    data, not a cursor. label names the database in the run log.

    Returns (None, None) when open_sqlite_db_readonly cannot open the file.
    Raises the read error when it is not a pending rollback, and
    UnsoundDatabaseError (a sqlite3.DatabaseError) when neither the rolled-back
    copy nor the file as found passes the integrity check.
    """
    db = open_sqlite_db_readonly(path)
    if db is None:
        return None, None
    journal = f'{path}-journal'
    try:
        return reader(db), None
    except sqlite3.OperationalError as ex:
        if not needs_rollback(ex, journal):
            raise
    finally:
        db.close()
    super_journal = names_super_journal(journal)
    with tempfile.TemporaryDirectory() as folder:
        if not super_journal:
            copy = os.path.join(folder, 'database')
            shutil.copyfile(path, copy)
            shutil.copyfile(journal, f'{copy}-journal')
            rolled_back, result = _read_rolled_back(copy, path, reader)
            if rolled_back:
                logfunc(f'{label} had a pending rollback journal; read from a '
                        'temporary copy after SQLite rolled it back')
                return result, journal
        as_found = os.path.join(folder, 'as_found')
        shutil.copyfile(path, as_found)
        db = sqlite3.connect(as_found)
        try:
            if not integrity_ok(db):
                if super_journal:
                    raise UnsoundDatabaseError('the rollback journal names a super-journal, so it '
                                               'was not played back, and the file as found did '
                                               'not pass the integrity check')
                raise UnsoundDatabaseError('neither the rolled-back copy nor the file as found '
                                           'passed the integrity check')
            result = reader(db)
        finally:
            db.close()
    if super_journal:
        logfunc(f'{label} had a rollback journal that names a super-journal, so it was not '
                'played back; read as found, with the journal ignored')
    else:
        logfunc(f'{label} had a rollback journal that SQLite did not roll back to a sound '
                'database; read as found, with the journal ignored')
    return result, None
