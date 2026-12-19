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
                self.assertEqual(row['Scheduled (observed)'], 'Yes' if item['by_field_226'] else 'Inferred')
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
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')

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
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')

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

    def test_a_10_121_row_near_a_field_226_row_does_not_mark_another(self):
        # the ordinary message is written 5 s after the pending text and sent 10 minutes later
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 1',
                     fx.push_name(fx.BASE + 125), fx.BASE + 725 - fx.COCOA)
        self.assertEqual(self._row('Scheduled text, pending')['Scheduled (observed)'], 'Yes')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')
        # with the pending text written away from that 10/121 row, it is left to the ordinary message
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ? WHERE Z_PK = 4', fx.push_name(fx.BASE + 200))
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')

    def test_a_message_sent_at_once_near_the_10_121_row_leaves_a_late_row_blank(self):
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 1',
                     fx.push_name(fx.BASE + 300), fx.BASE + 900 - fx.COCOA)
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 12',
                     fx.push_name(fx.BASE + 305), fx.BASE + 305 - fx.COCOA)
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')

    def test_a_field_226_row_without_field_1_leaves_late_rows_of_its_chat_blank(self):
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 1',
                     fx.push_name(fx.BASE + 300), fx.BASE + 900 - fx.COCOA)
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = NULL WHERE Z_PK = 4')
        self.assertEqual(self._row('Scheduled text, pending')['Scheduled (observed)'], 'Yes')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')
        # also when that field 226 is not read as a time
        self._update('UPDATE ZWAMEDIAITEM SET ZMETADATA = ? WHERE ZMESSAGE = 4', fx.metadata(5))
        self.assertEqual(self._row('Scheduled text, pending')['Scheduled (observed)'], '')
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')

    def test_two_messages_near_one_10_121_row_are_both_left_blank(self):
        # the row left by the message deleted before it was due (BASE + 300) is near both
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 1',
                     fx.push_name(fx.BASE + 300), fx.BASE + 900 - fx.COCOA)
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 12',
                     fx.push_name(fx.BASE + 302), fx.BASE + 902 - fx.COCOA)
        rows = self._rows()
        for message in ('Ordinary message', 'Ordinary message, status 6'):
            row = next(r for r in rows if r['Message'] == message)
            self.assertEqual((row['Scheduled (observed)'], row[WRITTEN_AT]), ('', ''), message)
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ? WHERE Z_PK = 12', fx.push_name(fx.BASE + 320))
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')

    def test_a_message_near_two_10_121_rows_is_left_blank(self):
        self._event_at(fx.BASE + 305)
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 1',
                     fx.push_name(fx.BASE + 302), fx.BASE + 902 - fx.COCOA)
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], '')

    def test_an_implausible_field_226_is_not_a_marker(self):
        for value in (1, fx.COCOA, 2 ** 40):
            with self.subTest(value=value):
                self._update('UPDATE ZWAMEDIAITEM SET ZMETADATA = ? WHERE ZMESSAGE = 4', fx.metadata(value))
                row = self._row('Scheduled text, pending')
                self.assertEqual((row['Scheduled (observed)'], row[SCHEDULED_FOR]), ('', ''))

    def test_a_10_121_row_listed_twice_by_the_media_join_counts_once(self):
        self._update('UPDATE ZWAMESSAGE SET ZPUSHNAME = ?, ZMESSAGEDATE = ? WHERE Z_PK = 1',
                     fx.push_name(fx.BASE + 300), fx.BASE + 900 - fx.COCOA)
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')
        for media in (201, 202):
            self._update('INSERT INTO ZWAMEDIAITEM (Z_PK, ZMESSAGE) VALUES (?, 11)', media)
        self.assertEqual(self._row('Ordinary message')['Scheduled (observed)'], 'Inferred')

    def test_a_stored_marker_and_an_inferred_one_read_differently(self):
        rows = self._rows()
        sent = next(r for r in rows if r['Message'] == 'Scheduled text, sent')
        deleted = next(r for r in rows if r['Message Type (as stored)'] == 14 and r[WRITTEN_AT])
        self.assertEqual((sent['Scheduled (observed)'], sent[SCHEDULED_FOR]), ('Yes', ''))
        self.assertEqual((deleted['Scheduled (observed)'], deleted[SCHEDULED_FOR]), ('Inferred', ''))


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
        self.assertEqual(parser._scheduled_marks([record]), [('', '', '')])  # pylint: disable=protected-access

    def test_rows_without_a_chat_are_not_matched_to_each_other(self):
        event = {'Z_PK': 1, 'ZISFROMME': 0, 'ZMESSAGETYPE': 10, 'ZGROUPEVENTTYPE': 121, 'ZCHATSESSION': None,
                 'ZMETADATA': None, 'MESSAGEPUSHNAME': None, 'ZMESSAGEDATE': fx.BASE - fx.COCOA}
        record = {'Z_PK': 2, 'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZGROUPEVENTTYPE': None, 'ZMETADATA': None,
                  'MESSAGEPUSHNAME': fx.push_name(fx.BASE), 'ZMESSAGEDATE': fx.BASE + 600 - fx.COCOA,
                  'ZCHATSESSION': None}
        self.assertEqual([m[0] for m in parser._scheduled_marks([event, record])], ['', ''])  # pylint: disable=protected-access

    def test_a_message_listed_twice_is_not_its_own_rival(self):
        event = {'Z_PK': 1, 'ZISFROMME': 0, 'ZMESSAGETYPE': 10, 'ZGROUPEVENTTYPE': 121, 'ZCHATSESSION': 1,
                 'ZMETADATA': None, 'MESSAGEPUSHNAME': None, 'ZMESSAGEDATE': fx.BASE - fx.COCOA}
        record = {'Z_PK': 2, 'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZGROUPEVENTTYPE': None, 'ZMETADATA': None,
                  'MESSAGEPUSHNAME': fx.push_name(fx.BASE), 'ZMESSAGEDATE': fx.BASE + 600 - fx.COCOA,
                  'ZCHATSESSION': 1}
        marks = parser._scheduled_marks([event, record, dict(record)])  # pylint: disable=protected-access
        self.assertEqual([m[0] for m in marks], ['', 'Inferred', 'Inferred'])

    def test_a_message_listed_twice_reads_the_same_when_one_copy_holds_field_226(self):
        event = {'Z_PK': 1, 'ZISFROMME': 0, 'ZMESSAGETYPE': 10, 'ZGROUPEVENTTYPE': 121, 'ZCHATSESSION': 1,
                 'ZMETADATA': None, 'MESSAGEPUSHNAME': None, 'ZMESSAGEDATE': fx.BASE - fx.COCOA}
        record = {'Z_PK': 2, 'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZGROUPEVENTTYPE': None, 'ZMETADATA': fx.metadata(0),
                  'MESSAGEPUSHNAME': fx.push_name(fx.BASE), 'ZMESSAGEDATE': fx.BASE + 600 - fx.COCOA,
                  'ZCHATSESSION': 1}
        for copies in ([record, dict(record, ZMETADATA=None)], [dict(record, ZMETADATA=None), record]):
            with self.subTest(first=copies[0]['ZMETADATA']):
                marks = parser._scheduled_marks([event] + copies)  # pylint: disable=protected-access
                self.assertEqual([m[0] for m in marks], ['', 'Yes', 'Yes'])

    @staticmethod
    def _message(pk, written, date, field_226=None, chat=1):
        return {'Z_PK': pk, 'ZISFROMME': 1, 'ZMESSAGETYPE': 0, 'ZGROUPEVENTTYPE': None, 'ZCHATSESSION': chat,
                'ZMETADATA': fx.metadata(field_226), 'MESSAGEPUSHNAME': fx.push_name(written),
                'ZMESSAGEDATE': date - fx.COCOA}

    @staticmethod
    def _event(pk, at, chat=1):
        return {'Z_PK': pk, 'ZISFROMME': 0, 'ZMESSAGETYPE': 10, 'ZGROUPEVENTTYPE': 121, 'ZCHATSESSION': chat,
                'ZMETADATA': None, 'MESSAGEPUSHNAME': None, 'ZMESSAGEDATE': at - fx.COCOA}

    def test_two_field_226_rows_near_one_10_121_row_do_not_free_another_for_a_late_row(self):
        base = fx.BASE
        records = [self._event(10, base + 1), self._event(11, base + 5),
                   self._message(1, base, base, base + 3600), self._message(2, base + 2, base + 2, base + 3600),
                   self._message(3, base + 8, base + 900)]
        marks = parser._scheduled_marks(records)  # pylint: disable=protected-access
        self.assertEqual([m[0] for m in marks], ['', '', 'Yes', 'Yes', ''])

    def test_the_order_of_the_rows_does_not_change_the_marks(self):
        base = fx.BASE
        records = [self._event(10, base - 3), self._event(11, base + 3),
                   self._message(1, base, base, base + 3600), self._message(3, base + 11, base + 900)]
        for ordered in (records, records[1::-1] + records[2:], records[::-1]):
            with self.subTest(order=[r['Z_PK'] for r in ordered]):
                marks = parser._scheduled_marks(ordered)  # pylint: disable=protected-access
                self.assertEqual({r['Z_PK']: m[0] for r, m in zip(ordered, marks)},
                                 {10: '', 11: '', 1: 'Yes', 3: ''})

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
