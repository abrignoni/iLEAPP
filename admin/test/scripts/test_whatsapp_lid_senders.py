"""WhatsApp - Messages LID columns on synthetic folders from synthetic_whatsapp_lid.py (all values invented)."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts.artifacts import whatsApp as parser  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_lid as fx  # noqa: E402  # pylint: disable=wrong-import-position

LID_COLUMNS = ('Sender Phone Number (from LID)', 'Sender Address Book Name (from LID)',
               'Sender Push Name (from LID)', 'Chat Phone Number (from LID)', 'Chat Address Book Name (from LID)')


def _run(mode):
    with tempfile.TemporaryDirectory() as directory:
        folder = pathlib.Path(directory) / 'private/var/mobile/Containers/Shared/AppGroup/A'
        fx.build(folder, mode)
        files = [str(p) for p in sorted(folder.glob('*.sqlite'))]
        headers, rows, _ = parser.whatsAppMessages.__wrapped__(SimpleNamespace(get_files_found=lambda: files))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    assert len(names) == len(rows[0])
    return {row[names.index('Message')]: dict(zip(names, row)) for row in rows}


def _lid(row):
    return tuple(row[c] for c in LID_COLUMNS)


class WhatsAppLidSenderTest(unittest.TestCase):
    def test_resolved_lid_sender_in_group(self):
        row = _run('account')['group resolved']
        self.assertEqual(row['Sender ID'], fx.L_RESOLVED)
        self.assertEqual(_lid(row), (fx.PHONE_RESOLVED, 'Book Resolved', 'Push Phone', '', ''))

    def test_unresolved_lid_shown_as_stored(self):
        row = _run('account')['group unresolved']
        self.assertEqual(row['Sender ID'], fx.L_UNRESOLVED)
        self.assertEqual(_lid(row)[:2], ('', ''))
        self.assertEqual(row['Sender Push Name (from LID)'], 'Push Unresolved')

    def test_one_to_one_lid_chat(self):
        row = _run('account')['lid one to one']
        self.assertEqual((row['Sender ID'], row['Chat ID']), (fx.L_CHAT, fx.L_CHAT))
        self.assertEqual(_lid(row), (fx.PHONE_CHAT, '', 'Push Lid', fx.PHONE_CHAT, ''))

    def test_pair_table_gives_the_same_mapping(self):
        row = _run('pair')['lid one to one']
        self.assertEqual(row['Sender Phone Number (from LID)'], fx.PHONE_CHAT)

    def test_missing_lid_sqlite(self):
        rows = _run('missing')
        self.assertEqual(_lid(rows['lid one to one']), ('', '', 'Push Lid', '', ''))
        # the address book ZLID path still names a LID it can match, but no phone number is invented
        self.assertEqual(_lid(rows['group resolved']), ('', 'Book Resolved', '', '', ''))
        self.assertEqual(rows['group resolved']['Sender ID'], fx.L_RESOLVED)

    def test_empty_mapping_tables(self):
        rows = _run('empty')
        self.assertEqual(_lid(rows['group resolved']), ('', 'Book Resolved', '', '', ''))
        self.assertEqual(rows['lid one to one']['Sender Phone Number (from LID)'], '')

    def test_phone_jid_rows_get_no_lid_values(self):
        rows = _run('account')
        self.assertEqual(_lid(rows['phone one to one']), ('', '', '', '', ''))
        self.assertEqual(_lid(rows['group phone']), ('', '', '', '', ''))

    def test_outgoing_row_chat_columns(self):
        row = _run('account')['lid outgoing']
        self.assertEqual(row['Sender Phone Number (from LID)'], '')
        self.assertEqual(row['Chat Phone Number (from LID)'], fx.PHONE_CHAT)


if __name__ == '__main__':
    unittest.main()
