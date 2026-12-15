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
neither does. The run log says which state was read.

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
import tempfile

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly

# https://www.sqlite.org/rescode.html#readonly_rollback
SQLITE_READONLY_ROLLBACK = 776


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


def _read_rolled_back(copy, path, reader):
    """(True, reader(db)) when SQLite restored pages to the copy and the result is sound.

    SQLite can delete a journal it decides not to play back, so a rollback is
    established by the copy's bytes differing from the evidence file after the read.
    """
    db = sqlite3.connect(copy)
    try:
        if not integrity_ok(db):
            return False, None
        result = reader(db)
    except sqlite3.DatabaseError:
        return False, None
    finally:
        db.close()
    return not filecmp.cmp(copy, path, shallow=False), result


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
    with tempfile.TemporaryDirectory() as folder:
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
                raise UnsoundDatabaseError('neither the rolled-back copy nor the file as found '
                                           'passed the integrity check')
            result = reader(db)
        finally:
            db.close()
    logfunc(f'{label} had a rollback journal that SQLite did not roll back to a sound '
            'database; read as found, with the journal ignored')
    return result, None
