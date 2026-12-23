"""A voicemail row's audio and transcript come from its own database folder, by exact name,
its two times are read with different epochs, a database with no map table reports the
receiver, and audio without a database is paired by folder. All data is synthetic."""
# pylint: disable=protected-access
import os
import plistlib
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import voicemail

DB = '/x/Library/Voicemail/voicemail.db'
AUDIO = ['/x/Library/Voicemail/12.amr',
         '/x/Library/Voicemail/A-357AF4B1/2.amr',
         '/x/Library/Voicemail/2.amr']


class FileBesideTest(unittest.TestCase):
    def test_exact_name_not_suffix(self):
        self.assertEqual(voicemail._file_beside(AUDIO, DB, '2.amr'), '/x/Library/Voicemail/2.amr')

    def test_per_account_folder_is_not_taken_for_the_top_level_store(self):
        self.assertIsNone(voicemail._file_beside(AUDIO[:2], DB, '2.amr'))

    def test_per_account_store_reads_its_own_folder(self):
        self.assertEqual(voicemail._file_beside(AUDIO, '/x/Library/Voicemail/A-357AF4B1/voicemail.db', '2.amr'),
                         '/x/Library/Voicemail/A-357AF4B1/2.amr')

    def test_missing_file_gives_none(self):
        self.assertIsNone(voicemail._file_beside(AUDIO, DB, '1.amr'))


class RowTimesTest(unittest.TestCase):
    def test_date_is_unix_and_trashed_date_is_cocoa(self):
        date, trashed = voicemail._row_times(1696289786, 717983239)
        self.assertEqual(date, datetime(2023, 10, 2, 23, 36, 26, tzinfo=timezone.utc))
        self.assertEqual(trashed, datetime(2023, 10, 2, 23, 47, 19, tzinfo=timezone.utc))

    def test_zero_and_null_are_blank(self):
        self.assertEqual(voicemail._row_times(0, 0), ('', ''))
        self.assertEqual(voicemail._row_times(None, None), ('', ''))
        self.assertEqual(voicemail._row_times(1696288851, 0)[1], '')


class ArtifactTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = os.path.join(temp.name, 'mobile', 'Library', 'Voicemail')
        os.makedirs(os.path.join(self.folder, 'A-1'))

    def run_artifact(self, files, infos=None):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_seeker=lambda: SimpleNamespace(file_infos=infos or {}))
        with mock.patch.object(voicemail, 'check_in_media', side_effect=lambda path, name: path):
            headers, rows, _ = voicemail.voicemail.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row, strict=True)) for row in rows]

    def database(self, columns, values, account=None):
        path = os.path.join(self.folder, 'voicemail.db')
        db = sqlite3.connect(path)
        db.execute(f'CREATE TABLE voicemail (ROWID INTEGER PRIMARY KEY, date, sender, callback_num, '
                   f'duration, trashed_date, flags{columns})')
        db.execute(f'INSERT INTO voicemail VALUES (1, 1696289786, "+15550100", NULL, 65, 0, 1{values})')
        if account:
            db.execute('CREATE TABLE map (account, label)')
            db.execute('INSERT INTO map VALUES (?, "L")', (account,))
        db.commit()
        db.close()
        return path

    def test_no_map_table_reports_the_receiver(self):
        row, = self.run_artifact([self.database(', receiver', ', "+15550199"')])
        self.assertEqual((row['Sender'], row['Receiver'], row['Callback Number'], row['Duration']),
                         ('+15550100', '+15550199', None, '00:01:05'))

    def test_no_receiver_column_still_gives_the_row(self):
        row, = self.run_artifact([self.database('', '')])
        self.assertEqual((row['Sender'], row['Receiver']), ('+15550100', None))

    def test_map_account_keeps_its_stored_name(self):
        row, = self.run_artifact([self.database(', receiver, label', ', "+15550199", "L"', account='SYNTHETIC')])
        self.assertEqual((row['Receiver'], row['Account (map.account)'], row['Duration']),
                         ('+15550199', 'SYNTHETIC', '00:01:05'))

    def loose_files(self):
        """Audio 1 in both folders, a transcript only in the per-account one."""
        files = [os.path.join(self.folder, '1.amr'), os.path.join(self.folder, 'A-1', '1.amr'),
                 os.path.join(self.folder, 'A-1', '1.transcript')]
        for path in files[:2]:
            with open(path, 'wb') as handle:
                handle.write(b'#!AMR\n')
        with open(files[2], 'wb') as handle:
            plistlib.dump({'transcriptionString': 'synthetic', 'confidence': 0.5}, handle)
        return files

    def test_loose_transcript_stays_with_its_own_folder(self):
        rows = self.run_artifact(self.loose_files())
        self.assertEqual([row['Transcript'] for row in rows], ['', 'synthetic'])

    def test_a_time_the_input_does_not_record_is_blank(self):
        files = self.loose_files()
        infos = {files[0]: SimpleNamespace(creation_date=0, modification_date=1696289786)}
        row = self.run_artifact(files, infos)[0]
        self.assertEqual(list(row.values())[:2], [datetime(2023, 10, 2, 23, 36, 26, tzinfo=timezone.utc), ''])
        self.assertEqual(list(row)[:2], ['File Modified', 'File Created or Changed'])


if __name__ == '__main__':
    unittest.main()
