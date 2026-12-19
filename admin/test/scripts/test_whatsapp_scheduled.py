"""WhatsApp - Messages: scheduled message columns, on a synthetic ChatStorage.sqlite from
synthetic_whatsapp_scheduled.py (every value invented)."""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts.artifacts import whatsApp as parser  # noqa: E402  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import convert_unix_ts_to_utc  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_scheduled as fx  # noqa: E402  # pylint: disable=wrong-import-position

SCHEDULED_FOR = 'Metadata Field 226 (scheduled time, observed)'
WRITTEN_AT = 'Push Name Field 1 (written time, observed)'


class WhatsAppScheduledTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.db, self.expected = fx.build(self.root)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _rows(self):
        ctx = SimpleNamespace(get_files_found=lambda: [str(self.db)], get_relative_path=str)
        with mock.patch.object(parser, 'check_in_media', side_effect=lambda _p, n='': n):
            headers, rows, _ = parser.whatsAppMessages.__wrapped__(ctx)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows]

    def _row(self, message):
        found = [r for r in self._rows() if r['Message'] == message]
        self.assertEqual(len(found), 1, message)
        return found[0]

    def _update(self, sql, *params):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute(sql, params)
            db.commit()

    def test_rows_match_expected(self):
        rows = self._rows()
        self.assertEqual(len(rows), len(self.expected))
        by_date = {}
        for row in rows:
            by_date.setdefault(row['Timestamp'], []).append(row)
        for item in self.expected:
            with self.subTest(z_pk=item['z_pk'], kind=item['kind']):
                candidates = by_date[convert_unix_ts_to_utc(item['message_date_utc'])]
                if item['kind'] == 'event':
                    row = next(r for r in candidates if r['Message Type (as stored)'] == 10)
                    self.assertEqual(row['System Event'], 'Message scheduled (observed)')
                    self.assertEqual(row['Direction'], '')  # system row, although ZISFROMME is 0
                    self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR], row[WRITTEN_AT]),
                                     ('', '', ''))
                    continue
                row = next(r for r in candidates if r['Message Type (as stored)'] != 10)
                if not item['marked']:
                    self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR], row[WRITTEN_AT]),
                                     ('', '', ''))
                    continue
                self.assertEqual(row['Scheduled (observed)'], 'Yes')
                self.assertEqual(row[SCHEDULED_FOR], convert_unix_ts_to_utc(item['scheduled_for_utc'])
                                 if item['pending_at_acquisition'] else '')
                self.assertEqual(row[WRITTEN_AT], convert_unix_ts_to_utc(item['written_utc']))

    def test_the_decoys_are_not_marked(self):
        for message in ('Ordinary message', 'Ordinary message, status 6', 'Ordinary message, date earlier',
                        'Incoming message'):
            with self.subTest(message=message):
                self.assertEqual(self._row(message)['Scheduled (observed)'], '')

    def test_a_plain_push_name_that_decodes_as_base64_is_not_a_time(self):
        # 'CAFE' decodes to field 1 = 1: the row stays marked by field 226, with no written time
        self._update("UPDATE ZWAMESSAGE SET ZPUSHNAME = 'CAFE' WHERE Z_PK = 4")
        row = self._row('Scheduled text, pending')
        self.assertEqual((row['Scheduled (observed)'], row[WRITTEN_AT]), ('Yes', ''))

    def test_only_field_226_marks_a_row(self):
        # the scheduled image sent and deleted for everyone lost its media item, so it has no field
        # 226 and is not marked, like the type 14 decoy
        rows = [r for r in self._rows() if r['Message Type (as stored)'] == 14]
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR], row[WRITTEN_AT]), ('', '', ''))

    def test_field_226_on_an_incoming_or_system_row_is_not_a_marker(self):
        self._update('INSERT INTO ZWAMEDIAITEM (Z_PK, ZMESSAGE, ZMETADATA) VALUES (301, 14, ?)', fx.metadata(fx.BASE))
        self._update('INSERT INTO ZWAMEDIAITEM (Z_PK, ZMESSAGE, ZMETADATA) VALUES (302, 3, ?)', fx.metadata(0))
        self._update('UPDATE ZWAMESSAGE SET ZMEDIAITEM = 301 WHERE Z_PK = 14')
        self._update('UPDATE ZWAMESSAGE SET ZMEDIAITEM = 302 WHERE Z_PK = 3')
        rows = self._rows()
        incoming = next(r for r in rows if r['Message'] == 'Incoming message')
        events = [r for r in rows if r['System Event'] == 'Message scheduled (observed)']
        for row in [incoming] + events:
            self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR], row[WRITTEN_AT]), ('', '', ''))

    def test_incoming_base64_push_name_is_ignored(self):
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ? WHERE Z_PK = 14', fx.push_name(fx.BASE))
        row = self._row('Incoming message')
        self.assertEqual((row['Scheduled (observed)'], row[WRITTEN_AT]), ('', ''))

    def test_metadata_stored_as_text_reads_blank(self):
        self._update("UPDATE ZWAMEDIAITEM SET ZMETADATA = 'text' WHERE ZMESSAGE = 4")
        row = self._row('Scheduled text, pending')
        self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR]), ('', ''))

    def test_store_without_push_name_column(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('ALTER TABLE ZWAMESSAGE DROP COLUMN ZPUSHNAME')
            db.commit()
        rows = self._rows()
        self.assertEqual(len(rows), len(self.expected))
        pending = self._row('Scheduled text, pending')
        self.assertEqual((pending['Scheduled (observed)'], pending[WRITTEN_AT]), ('Yes', ''))
        self.assertNotEqual(pending[SCHEDULED_FOR], '')
        # a sent one is still marked by field 226 (0, but present)
        sent = self._row('Scheduled text, sent')
        self.assertEqual((sent['Scheduled (observed)'], sent[WRITTEN_AT]), ('Yes', ''))

    def test_an_implausible_field_226_is_not_a_marker(self):
        for value in (1, fx.COCOA, 2 ** 40):
            with self.subTest(value=value):
                self._update('UPDATE ZWAMEDIAITEM SET ZMETADATA = ? WHERE ZMESSAGE = 4', fx.metadata(value))
                row = self._row('Scheduled text, pending')
                self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR]), ('', ''))


class ScheduledHelperTests(unittest.TestCase):

    def test_a_small_field_1_is_not_a_time(self):
        self.assertIsNone(parser._written_at('CAFE'))  # field 1 = 1  # pylint: disable=protected-access

    def test_a_field_1_past_2100_is_not_a_time(self):
        self.assertIsNone(parser._written_at(fx.push_name(2 ** 40)))  # pylint: disable=protected-access

    def test_field_226_keeps_zero_and_plausible_times_only(self):
        field_226 = parser._field_226  # pylint: disable=protected-access
        self.assertEqual(field_226(0), 0)
        self.assertEqual(field_226(fx.BASE), fx.BASE)
        self.assertEqual(field_226(4102444800), 4102444800)
        for value in (None, 1, 10 ** 9, 4102444801, 2 ** 40):
            with self.subTest(value=value):
                self.assertIsNone(field_226(value))

    def test_negative_field_226_is_not_a_marker(self):
        record = {'Z_PK': 1, 'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZGROUPEVENTTYPE': None,
                  'ZMETADATA': fx._vi(226, 2 ** 64 - 1),  # pylint: disable=protected-access
                  'MESSAGEPUSHNAME': None, 'ZMESSAGEDATE': 0, 'ZCHATSESSION': 1}
        self.assertEqual(parser._scheduled(record), ('', '', ''))  # pylint: disable=protected-access

    def test_written_at_needs_strict_base64_and_a_positive_field_1(self):
        for value in (None, '', 'not base64!', 7, fx.push_name(0)):
            with self.subTest(value=value):
                self.assertIsNone(parser._written_at(value))  # pylint: disable=protected-access
        self.assertEqual(parser._written_at(fx.push_name(fx.BASE)), fx.BASE)  # pylint: disable=protected-access

    def test_field_226_absent_and_zero_are_told_apart(self):
        self.assertIsNone(parser._varint_field(b'', 226))  # pylint: disable=protected-access
        self.assertEqual(parser._varint_field(fx.metadata(0), 226), 0)  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
