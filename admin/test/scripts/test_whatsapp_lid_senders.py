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


def _run(mode, book_elsewhere=False):
    """Run the artifact on one synthetic container. With book_elsewhere, its ContactsV2.sqlite is moved to another
    app group folder and listed first, where a first-match lookup by file name would find it."""
    with tempfile.TemporaryDirectory() as directory:
        groups = pathlib.Path(directory) / 'private/var/mobile/Containers/Shared/AppGroup'
        folder = groups / 'B'
        fx.build(folder, mode)
        files = [str(p) for p in sorted(folder.glob('*.sqlite'))]
        if book_elsewhere:
            other = groups / 'A' / 'ContactsV2.sqlite'
            other.parent.mkdir()
            (folder / 'ContactsV2.sqlite').rename(other)
            files = [str(other)] + [f for f in files if not f.endswith('ContactsV2.sqlite')]
        headers, rows, _ = parser.whatsAppMessages.__wrapped__(
            SimpleNamespace(get_files_found=lambda: files, get_relative_path=str))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    assert len(names) == len(rows[0])
    return {row[names.index('Message')]: dict(zip(names, row)) for row in rows}


def _lid(row):
    return tuple(row[c] for c in LID_COLUMNS)


class WhatsAppLidSenderTest(unittest.TestCase):
    def test_resolved_lid_sender_in_group(self):
        row = _run('account')['group resolved']
        self.assertEqual(row['Sender ID'], fx.L_RESOLVED)
        # the contact whose ZWHATSAPPID is the number, not the different contact whose ZLID is the LID
        self.assertEqual(_lid(row), (fx.PHONE_RESOLVED, 'Book By Phone', 'Push Phone', '', ''))

    def test_unresolved_lid_shown_as_stored(self):
        row = _run('account')['group unresolved']
        self.assertEqual(row['Sender ID'], fx.L_UNRESOLVED)
        self.assertEqual(_lid(row)[:2], ('', ''))
        self.assertEqual(row['Sender Push Name (from LID)'], 'Push Unresolved')

    def test_one_to_one_lid_chat(self):
        row = _run('account')['lid one to one']
        self.assertEqual((row['Sender ID'], row['Chat ID']), (fx.L_CHAT, fx.L_CHAT))
        # a number is stored but no contact has it as ZWHATSAPPID, so the ZLID contact gives the name
        self.assertEqual(_lid(row), (fx.PHONE_CHAT, 'Book Lid Chat', 'Push Lid', fx.PHONE_CHAT, 'Book Lid Chat'))

    def test_pair_table_gives_the_same_mapping(self):
        row = _run('pair')['lid one to one']
        self.assertEqual(row['Sender Phone Number (from LID)'], fx.PHONE_CHAT)

    def test_missing_lid_sqlite(self):
        rows = _run('missing')
        self.assertEqual(_lid(rows['lid one to one']), ('', 'Book Lid Chat', 'Push Lid', '', 'Book Lid Chat'))
        # the address book ZLID path still names a LID it can match, but no phone number is invented
        self.assertEqual(_lid(rows['group resolved']), ('', 'Book By Lid', '', '', ''))
        self.assertEqual(rows['group resolved']['Sender ID'], fx.L_RESOLVED)

    def test_empty_mapping_tables(self):
        rows = _run('empty')
        self.assertEqual(_lid(rows['group resolved']), ('', 'Book By Lid', '', '', ''))
        self.assertEqual(rows['lid one to one']['Sender Phone Number (from LID)'], '')

    def test_phone_jid_rows_get_no_lid_values(self):
        rows = _run('account')
        self.assertEqual(_lid(rows['phone one to one']), ('', '', '', '', ''))
        self.assertEqual(_lid(rows['group phone']), ('', '', '', '', ''))

    def test_outgoing_row_chat_columns(self):
        row = _run('account')['lid outgoing']
        self.assertEqual(row['Sender Phone Number (from LID)'], '')
        self.assertEqual(row['Chat Phone Number (from LID)'], fx.PHONE_CHAT)

    def test_lid_with_no_mapping_takes_the_zlid_contact(self):
        row = _run('account')['group book only']
        self.assertEqual(row['Sender ID'], fx.L_BOOKONLY)
        self.assertEqual(_lid(row), ('', 'Book By Lid Only', '', '', ''))

    def test_lid_with_two_numbers_stays_blank(self):
        for mode in ('account', 'pair'):
            with self.subTest(mode=mode):
                row = _run(mode)['group two numbers']
                self.assertEqual(row['Sender ID'], fx.L_TWO)
                # no number is chosen, so neither number's contact or push name is used
                self.assertEqual(_lid(row), ('', 'Book Two Lid', 'Push Two Lid', '', ''))

    def test_contacts_from_another_folder_are_not_used(self):
        rows = _run('account', book_elsewhere=True)
        self.assertEqual(_lid(rows['group resolved']), (fx.PHONE_RESOLVED, '', 'Push Phone', '', ''))
        self.assertEqual(_lid(rows['lid one to one']), (fx.PHONE_CHAT, '', 'Push Lid', fx.PHONE_CHAT, ''))

    def test_non_text_jid_gives_blanks(self):
        lid = parser._Lid({})  # pylint: disable=protected-access
        for value in (None, 5, 5.0, b'1@lid'):
            with self.subTest(value=value):
                self.assertEqual(parser._resolve_lid(lid, {}, value), ('', '', ''))  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
