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
from scripts.artifacts import whatsApp as parser  # noqa: E402  # pylint: disable=wrong-import-position
import synthetic_whatsapp_business_template as fx  # noqa: E402  # pylint: disable=wrong-import-position

GROUP = 'private/var/mobile/Containers/Shared/AppGroup/BBBBBBBB-0000-4000-8000-000000000002'


def _run(app):
    with tempfile.TemporaryDirectory() as directory:
        path = fx.build(pathlib.Path(directory) / GROUP, app)
        headers, rows, _ = parser.whatsAppMessages.__wrapped__(
            SimpleNamespace(get_files_found=lambda: [str(path)]))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


def _type(row):
    return str(row['Message Type (as stored)'])


class BusinessTemplateTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.rows = _run('business')

    def _row_with(self, value):
        found = [r for r in self.rows if value in (r['Message'] or '')]
        self.assertEqual(len(found), 1, f'rows whose Message holds {value!r}')
        return found[0]

    def test_every_row_is_reported(self):
        # the cut blob and the row with no media item do not stop the artifact
        self.assertEqual(len(self.rows), 7)

    def test_template_body_is_the_message(self):
        row = self._row_with(fx.BODY_PLAIN)
        self.assertEqual(_type(row), '19')
        self.assertEqual(row['Message'], fx.BODY_PLAIN)

    def test_buttons_follow_the_body_one_per_line(self):
        row = self._row_with(fx.BODY_BUTTONS)
        self.assertEqual(row['Message'], '\n'.join((
            fx.BODY_BUTTONS,
            f'[Button: {fx.BUTTON_URL_TEXT}] {fx.BUTTON_URL}',
            f'[Button: {fx.BUTTON_REPLY_TEXT}]')))

    def test_quick_reply_id_and_uninterpreted_fields_are_not_printed(self):
        row = self._row_with(fx.BODY_BUTTONS)
        for value in (fx.BUTTON_REPLY_ID, 'synthetic-'):
            self.assertNotIn(value, row['Message'])

    def test_only_the_unreadable_type_19_rows_stay_blank(self):
        # four type 19 rows have no ZTEXT: two readable templates, one cut blob, one with no media item
        blank = [r for r in self.rows if _type(r) == '19' and not r['Message']]
        self.assertEqual(len(blank), 2)

    def test_type_19_with_its_own_ztext_keeps_it(self):
        row = self._row_with(fx.ZTEXT_KEPT)
        self.assertEqual(row['Message'], fx.ZTEXT_KEPT)

    def test_field_24_on_another_message_type_is_not_read_as_a_template(self):
        for row in self.rows:
            self.assertNotIn(fx.BODY_NOT_TYPE_19, row['Message'] or '')
            self.assertNotIn(fx.BODY_WITH_ZTEXT, row['Message'] or '')

    def test_template_in_the_personal_app_is_read_too(self):
        messages = [r['Message'] for r in _run('personal')]
        self.assertIn(fx.PERSONAL_BODY, messages)


class TemplateTextTests(unittest.TestCase):

    def test_not_a_blob_or_no_field_24_yields_nothing(self):
        for value in (None, 'text', 7, b'', b'\x08\x01', fx._field(24, 2, b'\x08\x01')):  # pylint: disable=protected-access
            with self.subTest(value=value):
                self.assertEqual(parser._template_text(value), '')  # pylint: disable=protected-access

    def test_body_is_kept_as_stored(self):
        blob = fx.template_metadata('  body with spaces\n')
        self.assertEqual(parser._template_text(blob), '  body with spaces\n')  # pylint: disable=protected-access

    def test_url_button_without_text(self):
        blob = fx.template_metadata('body', (('url', '', fx.BUTTON_URL),))
        self.assertEqual(parser._template_text(blob), f'body\n[Button] {fx.BUTTON_URL}')  # pylint: disable=protected-access

    def test_a_field_24_without_a_template_does_not_hide_a_later_one(self):
        blob = fx._field(24, 2, b'') + fx.template_metadata('body')  # pylint: disable=protected-access
        self.assertEqual(parser._template_text(blob), 'body')  # pylint: disable=protected-access

    def test_unknown_app_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                fx.build(directory, 'other')


if __name__ == '__main__':
    unittest.main()
