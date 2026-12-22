"""Reactions, channel tallies, group events and receipts show the body of a business template message.

Synthetic databases: the template blobs come from synthetic_whatsapp_business_template.py and every
value is invented.
"""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts import whatsapp_template  # noqa: E402  # pylint: disable=wrong-import-position
from scripts.artifacts import whatsAppExtended, whatsAppMessageReceipts  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_business_template as fx  # noqa: E402  # pylint: disable=wrong-import-position
import test_whatsapp_message_receipts as receipts  # noqa: E402  # pylint: disable=wrong-import-position

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/BBBBBBBB-0000-4000-8000-000000000002'
CHAT = '5550002@s.whatsapp.net'
# Every message of the fixture in Z_PK order: a template with a body, one with buttons too, one with
# its own ZTEXT, two of type 0, then a cut blob, no media item, a reply, and buttons without a body.
TEXTS = [fx.BODY_PLAIN, fx.BODY_BUTTONS, fx.ZTEXT_KEPT, fx.ORDINARY_TEXT, None, None, None, fx.REPLY_TEXT, None]


def tally():
    """ZRECEIPTINFO field 7.3 with one (emoji, count) pair."""
    return receipts._text(7, receipts._text(3, receipts._text(  # pylint: disable=protected-access
        1, receipts._text(1, 'A') + receipts._int(2, 5))))  # pylint: disable=protected-access


class TemplateTextTests(unittest.TestCase):

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = pathlib.Path(temp.name) / GROUP
        self.db = str(fx.build(self.folder))
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('ALTER TABLE ZWAMESSAGE ADD COLUMN ZGROUPEVENTTYPE INTEGER DEFAULT 2')
            db.execute('ALTER TABLE ZWAMESSAGE ADD COLUMN ZMESSAGEINFO INTEGER')
            db.execute('UPDATE ZWAMESSAGE SET ZMESSAGEINFO = Z_PK')
            db.execute('CREATE TABLE ZWAMESSAGEINFO (Z_PK INTEGER PRIMARY KEY, ZRECEIPTINFO BLOB)')
            db.executemany('INSERT INTO ZWAMESSAGEINFO VALUES (?, ?)',
                           [(pk, receipts.shape_two(f'R{pk}', 'A') + tally()) for pk in range(1, len(TEXTS) + 1)])
            db.commit()

    def _column(self, function, name, files=None):
        context = SimpleNamespace(get_files_found=lambda: files or [self.db], get_relative_path=str)
        headers, rows, _ = function.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [row[names.index(name)] for row in rows]

    def test_extended_artifacts(self):
        for function, name in ((whatsAppExtended.whatsAppReactions, 'Message'),
                               (whatsAppExtended.whatsAppChannelReactionTallies, 'Message'),
                               (whatsAppExtended.whatsAppGroupEvents, 'Text')):
            with self.subTest(function.__name__):
                self.assertEqual(self._column(function, name), TEXTS)

    def test_receipts_of_a_message_and_of_a_reaction(self):
        infra = receipts.make_infra(str(self.folder), [('synthetic-stanza-1', CHAT), ('R1', CHAT)])
        files = [infra, self.db]
        self.assertEqual(self._column(whatsAppMessageReceipts.whatsAppMessageReceipts, 'Item', files),
                         ['Message', 'Reaction'])
        self.assertEqual(self._column(whatsAppMessageReceipts.whatsAppMessageReceipts, 'Message', files),
                         [fx.BODY_PLAIN] * 2)

    def test_no_media_table_gives_no_bodies(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute('DROP TABLE ZWAMEDIAITEM')
            db.commit()
        self.assertEqual(whatsapp_template.template_bodies(self.db), {})
        self.assertEqual(self._column(whatsAppExtended.whatsAppGroupEvents, 'Text')[0], None)


if __name__ == '__main__':
    unittest.main()
