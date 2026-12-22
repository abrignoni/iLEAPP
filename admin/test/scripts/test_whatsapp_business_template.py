"""WhatsApp - Messages: business template messages (ZMESSAGETYPE 19), on synthetic databases from
synthetic_whatsapp_business_template.py (all values invented).

On the observed type 19 rows ZTEXT was empty and the text was in ZWAMEDIAITEM.ZMETADATA,
field 24 -> 1 (6 body, 8 buttons).
"""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts import whatsapp_template  # noqa: E402  # pylint: disable=wrong-import-position
from scripts.artifacts import whatsApp as parser  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_business_template as fx  # noqa: E402  # pylint: disable=wrong-import-position

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/BBBBBBBB-0000-4000-8000-000000000002'


def _run(app):
    with tempfile.TemporaryDirectory() as directory:
        path = fx.build(pathlib.Path(directory) / GROUP, app)
        headers, rows, _ = parser.whatsAppMessages.__wrapped__(
            SimpleNamespace(get_files_found=lambda: [str(path)], get_relative_path=str))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


def _type(row):
    return str(row['Message Type (as stored)'])


BUTTONS = 'Template Buttons (built from metadata field 24, observed)'


class BusinessTemplateTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = _run('business')

    def _row_with(self, value, column='Message'):
        found = [r for r in self.rows if value in (r[column] or '')]
        self.assertEqual(len(found), 1, f'rows whose {column} holds {value!r}')
        return found[0]

    def test_every_row_is_reported(self):
        # the cut blob and the row with no media item do not stop the artifact
        self.assertEqual(len(self.rows), 9)

    def test_template_body_is_the_message(self):
        row = self._row_with(fx.BODY_PLAIN)
        self.assertEqual(_type(row), '19')
        self.assertEqual(row['Message'], fx.BODY_PLAIN)
        self.assertEqual(row[BUTTONS], '')

    def test_buttons_are_in_their_own_column_and_message_holds_only_the_body(self):
        row = self._row_with(fx.BODY_BUTTONS)
        self.assertEqual(row['Message'], fx.BODY_BUTTONS)
        self.assertEqual(row[BUTTONS], '\n'.join((
            f'[Button: {fx.BUTTON_URL_TEXT}] {fx.BUTTON_URL}',
            f'[Button: {fx.BUTTON_REPLY_TEXT}]')))

    def test_no_message_holds_built_text(self):
        for row in self.rows:
            self.assertNotIn('[Button', row['Message'] or '')

    def test_buttons_without_a_body_leave_message_blank(self):
        row = self._row_with(fx.BUTTON_ONLY_TEXT, BUTTONS)
        self.assertEqual(_type(row), '19')
        self.assertFalse(row['Message'])
        self.assertEqual(row[BUTTONS], f'[Button: {fx.BUTTON_ONLY_TEXT}] {fx.BUTTON_URL}')

    def test_quick_reply_id_and_uninterpreted_fields_are_not_printed(self):
        row = self._row_with(fx.BODY_BUTTONS)
        for value in (fx.BUTTON_REPLY_ID, 'synthetic-'):
            self.assertNotIn(value, row['Message'])
            self.assertNotIn(value, row[BUTTONS])

    def test_only_type_19_rows_without_a_readable_body_stay_blank(self):
        # five type 19 rows have no ZTEXT: two with a body, the cut blob, the row with no media
        # item and the template with buttons and no body
        blank = [r for r in self.rows if _type(r) == '19' and not r['Message']]
        self.assertEqual(len(blank), 3)

    def test_a_reply_quoting_a_template_shows_its_body(self):
        row = self._row_with(fx.REPLY_TEXT)
        self.assertEqual(row['Quoted Message'], fx.BODY_PLAIN)

    def test_type_19_with_its_own_ztext_keeps_it(self):
        row = self._row_with(fx.ZTEXT_KEPT)
        self.assertEqual(row['Message'], fx.ZTEXT_KEPT)
        self.assertEqual(row[BUTTONS], '')

    def test_field_24_on_another_message_type_is_not_read_as_a_template(self):
        for row in self.rows:
            self.assertNotIn(fx.BODY_NOT_TYPE_19, row['Message'] or '')
            self.assertNotIn(fx.BODY_WITH_ZTEXT, row['Message'] or '')
            if _type(row) != '19':
                self.assertEqual(row[BUTTONS], '')

    def test_template_in_the_personal_app_is_read_too(self):
        messages = [r['Message'] for r in _run('personal')]
        self.assertIn(fx.PERSONAL_BODY, messages)


class TemplateTests(unittest.TestCase):

    def test_not_a_blob_or_no_field_24_yields_nothing(self):
        for value in (None, 'text', 7, b'', b'\x08\x01', fx._field(24, 2, b'\x08\x01')):  # pylint: disable=protected-access
            with self.subTest(value=value):
                self.assertEqual(parser._template(value), ('', ''))  # pylint: disable=protected-access

    def test_body_is_kept_as_stored(self):
        blob = fx.template_metadata('  body with spaces\n')
        self.assertEqual(parser._template(blob), ('  body with spaces\n', ''))  # pylint: disable=protected-access

    def test_url_button_without_text(self):
        blob = fx.template_metadata('body', (('url', '', fx.BUTTON_URL),))
        self.assertEqual(parser._template(blob), ('body', f'[Button] {fx.BUTTON_URL}'))  # pylint: disable=protected-access

    def test_a_field_24_without_a_template_does_not_hide_a_later_one(self):
        blob = fx._field(24, 2, b'') + fx.template_metadata('body')  # pylint: disable=protected-access
        self.assertEqual(parser._template(blob)[0], 'body')  # pylint: disable=protected-access

    def test_message_text_reads_the_template_only_for_type_19_without_text(self):
        blob = fx.template_metadata('body')
        message_text = parser._message_text  # pylint: disable=protected-access
        self.assertEqual(message_text(None, 19, blob), 'body')
        self.assertEqual(message_text('', 19, blob), 'body')
        self.assertEqual(message_text('stored', 19, blob), 'stored')
        self.assertIsNone(message_text(None, 0, blob))
        self.assertIsNone(message_text(None, 19, None))

    def test_a_line_break_inside_a_button_does_not_make_another_button(self):
        blob = fx.template_metadata('body', (('url', 'Open]\n[Button: Stop', 'https://example.com/a\r\nb'),))
        buttons = parser._template(blob)[1]  # pylint: disable=protected-access
        self.assertEqual(buttons, '[Button: Open]\\n[Button: Stop] https://example.com/a\\r\\nb')
        self.assertNotIn('\n', buttons)

    def test_a_template_cut_inside_a_button_keeps_the_body_and_says_so(self):
        field = fx._field  # pylint: disable=protected-access
        cut_button = field(8, 2, field(2, 2, field(1, 2, 'Track') + field(2, 2, 'https://example.com')))[:-4]
        blob = field(24, 2, field(1, 2, field(6, 2, 'body') + cut_button))
        self.assertEqual(parser._template(blob), ('body', whatsapp_template._TEMPLATE_CUT))  # pylint: disable=protected-access

    def test_a_button_read_before_the_cut_is_kept(self):
        field = fx._field  # pylint: disable=protected-access
        button = field(8, 2, field(1, 2, field(1, 2, 'Stop alerts')))
        blob = field(24, 2, field(1, 2, field(6, 2, 'body') + button + b'\x42\x50\x0a'))
        self.assertEqual(parser._template(blob),  # pylint: disable=protected-access
                         ('body', '[Button: Stop alerts]\n' + whatsapp_template._TEMPLATE_CUT))  # pylint: disable=protected-access

    def test_a_complete_template_is_not_marked(self):
        blob = fx.template_metadata(fx.BODY_BUTTONS, (('url', fx.BUTTON_URL_TEXT, fx.BUTTON_URL),),
                                    extra_top_fields=True)
        self.assertNotIn(whatsapp_template._TEMPLATE_CUT, parser._template(blob)[1])  # pylint: disable=protected-access

    def test_unknown_app_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                fx.build(directory, 'other')


if __name__ == '__main__':
    unittest.main()
