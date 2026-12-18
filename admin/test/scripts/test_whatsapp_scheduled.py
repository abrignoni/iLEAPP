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
                    self.assertEqual(row['Direction'], 'Incoming')  # ZISFROMME 0, as stored
                    self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR], row[WRITTEN_AT]),
                                     ('', '', ''))
                    continue
                row = next(r for r in candidates if r['Message Type (as stored)'] != 10)
                if not item['scheduled']:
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
        # 'CAFE' decodes to field 1 = 1, which would put the message 56 years after it was written
        self._update("UPDATE ZWAMESSAGE SET ZPUSHNAME = 'CAFE' WHERE Z_PK = 1")
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')

    def _event_at(self, unix, pk=90):
        self._update('INSERT INTO ZWAMESSAGE (Z_PK, ZMESSAGEDATE, ZISFROMME, ZMESSAGETYPE, ZGROUPEVENTTYPE, '
                     'ZCHATSESSION) VALUES (?, ?, 0, 10, 121, 1)', pk, unix - fx.COCOA)

    def test_sixty_seconds_is_not_late_and_sixty_one_is(self):
        self._event_at(fx.BASE)
        self._update('UPDATE ZWAMESSAGE SET ZMESSAGEDATE = ZMESSAGEDATE + 60 WHERE Z_PK = 1')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')
        self._update('UPDATE ZWAMESSAGE SET ZMESSAGEDATE = ZMESSAGEDATE + 1 WHERE Z_PK = 1')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Yes')

    def test_late_needs_a_10_121_row_in_the_same_chat_near_field_1(self):
        self._update('UPDATE ZWAMESSAGE SET ZMESSAGEDATE = ZMESSAGEDATE + 600 WHERE Z_PK = 1')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')
        self._event_at(fx.BASE + 11)
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')
        self._update('UPDATE ZWAMESSAGE SET ZCHATSESSION = 2 WHERE Z_PK = 90')
        self._event_at(fx.BASE - 10, pk=91)
        self._update('UPDATE ZWAMESSAGE SET ZCHATSESSION = 2 WHERE Z_PK = 91')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')
        self._update('UPDATE ZWAMESSAGE SET ZCHATSESSION = 1 WHERE Z_PK = 91')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Yes')

    def test_deleted_for_everyone_a_day_later_without_10_121_is_not_marked(self):
        row = next(r for r in self._rows() if r['Message Type (as stored)'] == 14 and r['Direction'] == 'Outgoing'
                   and r['Scheduled (observed)'] == '')
        self.assertEqual(row[WRITTEN_AT], '')

    def test_more_than_fifteen_days_late_is_not_read_as_scheduled(self):
        self._event_at(fx.BASE)
        self._update('UPDATE ZWAMESSAGE SET ZMESSAGEDATE = ZMESSAGEDATE + 15 * 86400 + 1 WHERE Z_PK = 1')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')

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
        # a sent one is still marked by field 226 (0, but present); without ZPUSHNAME the image sent and
        # deleted for everyone, which lost its media item, is no longer recognised
        sent = self._row('Scheduled text, sent')
        self.assertEqual((sent['Scheduled (observed)'], sent[WRITTEN_AT]), ('Yes', ''))
        deleted = [r for r in rows if r['Message Type (as stored)'] == 14]
        self.assertEqual([r['Scheduled (observed)'] for r in deleted], ['', ''])


class ScheduledHelperTests(unittest.TestCase):

    def test_a_small_field_1_is_not_a_time(self):
        self.assertIsNone(parser._written_at('CAFE'))  # field 1 = 1  # pylint: disable=protected-access

    def test_negative_field_226_is_not_a_marker(self):
        record = {'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZMETADATA': fx._vi(226, 2 ** 64 - 1),  # pylint: disable=protected-access
                  'MESSAGEPUSHNAME': None, 'ZMESSAGEDATE': 0, 'ZCHATSESSION': 1}
        self.assertEqual(parser._scheduled(record, {}), ('', '', ''))  # pylint: disable=protected-access

    def test_rows_without_a_chat_are_not_matched_to_each_other(self):
        event = {'ZMESSAGETYPE': 10, 'ZGROUPEVENTTYPE': 121, 'ZCHATSESSION': None, 'ZMESSAGEDATE': fx.BASE - fx.COCOA}
        self.assertEqual(parser._scheduling_rows([event]), {})  # pylint: disable=protected-access
        record = {'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZMETADATA': None, 'MESSAGEPUSHNAME': fx.push_name(fx.BASE),
                  'ZMESSAGEDATE': fx.BASE + 600 - fx.COCOA, 'ZCHATSESSION': None}
        self.assertEqual(parser._scheduled(record, {None: [fx.BASE]})[0], '')  # pylint: disable=protected-access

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
