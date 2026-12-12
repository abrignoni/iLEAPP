"""Apple Email Body read from synthetic MessageData folders (partial.emlx, full.emlx, .emlxpart)."""
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import mailprotect  # pylint: disable=wrong-import-position

body_of = mailprotect._message_body  # pylint: disable=protected-access
folders_of = mailprotect._message_folders  # pylint: disable=protected-access

HEAD = b'From: a@example.test\nSubject: synthetic\nMIME-Version: 1.0\n'
HTML = b'<p>Hello world</p><a href="https://example.test/x">x</a>'
HTML_QP = b'<p>Hello =\nworld</p><a href=3D"https://example.test/x">x</a>'
HTML_BODY = ('Hello world\nx [1]', '[1] https://example.test/x')


def leaf(content_type, encoding=b'7bit', body=b'', extra=b''):
    return (b'Content-Type: ' + content_type + b'\nContent-Transfer-Encoding: ' + encoding
            + b'\n' + extra + b'\n' + body + b'\n')


def multipart(subtype, *parts, boundary=b'B'):
    out = b'Content-Type: multipart/' + subtype + b'; boundary="' + boundary + b'"\n\n'
    for part in parts:
        out += b'--' + boundary + b'\n' + part
    return out + b'--' + boundary + b'--\n'


ALTERNATIVE = HEAD + multipart(b'alternative', leaf(b'text/plain; charset=utf-8', b'base64'),
                               leaf(b'text/html; charset=utf-8', b'quoted-printable'))


class MailBodyTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.dir = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def folder(self, **files):
        """Write files into the folder and return {name: path}; '_' in a keyword stands for '.'."""
        paths = {}
        for key, data in files.items():
            name = key.replace('_', '.')
            (self.dir / name).write_bytes(data)
            paths[name] = str(self.dir / name)
        return paths

    def test_single_part_html_is_read_from_1_emlxpart(self):
        files = self.folder(partial_emlx=HEAD + leaf(b'text/html; charset=utf-8', b'quoted-printable'),
                            **{'1_emlxpart': HTML_QP})
        self.assertEqual(body_of(files), (*HTML_BODY, files['1.emlxpart']))

    def test_alternative_with_only_the_html_part_downloaded(self):
        files = self.folder(partial_emlx=ALTERNATIVE, **{'2_emlxpart': HTML_QP})
        self.assertEqual(body_of(files), (*HTML_BODY, files['2.emlxpart']))

    def test_alternative_with_the_plain_part_downloaded_reports_plain(self):
        files = self.folder(partial_emlx=ALTERNATIVE, **{'1_emlxpart': b'UGxhaW4gdGV4dA0Kc2Vjb25k\n',
                                                         '2_emlxpart': HTML_QP})
        self.assertEqual(body_of(files), ('Plain text\nsecond', '', files['1.emlxpart']))

    def test_nested_sections_skip_an_attachment(self):
        message = HEAD + multipart(
            b'mixed',
            leaf(b'text/plain', extra=b'Content-Disposition: attachment; filename="a.txt"\n'),
            multipart(b'alternative', leaf(b'text/plain'), leaf(b'text/html'), boundary=b'C'))
        files = self.folder(partial_emlx=message, **{'1_emlxpart': b'attached file text',
                                                     '2.2_emlxpart': HTML})
        self.assertEqual(body_of(files), (*HTML_BODY, files['2.2.emlxpart']))

    def test_full_emlx_body_is_read_inline(self):
        message = HEAD + multipart(b'alternative', leaf(b'text/plain', body=b'Inline plain'),
                                   leaf(b'text/html', body=HTML))
        files = self.folder(full_emlx=message)
        self.assertEqual(body_of(files), ('Inline plain', '', files['full.emlx']))

    def test_full_emlx_is_preferred_over_partial(self):
        files = self.folder(partial_emlx=HEAD + leaf(b'text/plain'), **{'1_emlxpart': b'From the part'},
                            full_emlx=HEAD + leaf(b'text/plain', body=b'From full'))
        self.assertEqual(body_of(files), ('From full', '', files['full.emlx']))

    def test_no_part_files_leaves_body_blank(self):
        self.assertEqual(body_of(self.folder(partial_emlx=ALTERNATIVE)), ('', '', ''))
        self.assertEqual(body_of({}), ('', '', ''))

    def test_a_body_stored_in_partial_wins_over_a_part_file(self):
        files = self.folder(partial_emlx=HEAD + leaf(b'text/plain', body=b'Stored inline'),
                            **{'1_emlxpart': b'From the part'})
        self.assertEqual(body_of(files), ('Stored inline', '', files['partial.emlx']))

    def test_a_leading_byte_count_keeps_the_plist_trailer_out(self):
        message = HEAD + leaf(b'text/plain', body=b'Counted body')
        trailer = b'<?xml version="1.0"?>\n<plist version="1.0"><dict/></plist>\n'
        files = self.folder(full_emlx=str(len(message)).encode() + b'\n' + message + trailer)
        self.assertEqual(body_of(files), ('Counted body', '', files['full.emlx']))

    def test_an_attached_message_is_not_entered(self):
        inner = b'Content-Type: message/rfc822\n\n' + HEAD + leaf(b'text/plain', body=b'Inner text')
        message = HEAD + multipart(b'mixed', inner, leaf(b'text/html', body=HTML))
        files = self.folder(full_emlx=message)
        self.assertEqual(body_of(files), (*HTML_BODY, files['full.emlx']))

    def test_the_declared_charset_is_used(self):
        files = self.folder(partial_emlx=HEAD + leaf(b'text/plain; charset=iso-8859-1', b'quoted-printable'),
                            **{'1_emlxpart': b'caf=E9'})
        self.assertEqual(body_of(files)[0], 'café')

    def test_a_charset_that_refuses_replace_falls_back_to_utf8(self):
        # The idna codec exists but raises UnicodeError for errors='replace'
        files = self.folder(full_emlx=HEAD + leaf(b'text/plain; charset=idna', body=b'Plain text'))
        self.assertEqual(body_of(files)[0], 'Plain text')

    def test_a_codec_that_makes_lone_surrogates_is_cleaned(self):
        # unicode_escape turns the text \ud800 into a lone surrogate, which SQLite refuses
        files = self.folder(full_emlx=HEAD + leaf(b'text/plain; charset=unicode_escape',
                                                  body=b'\\ud800 Plain text'))
        self.assertEqual(body_of(files)[0], '? Plain text')

    def test_parts_nested_too_deeply_leave_this_body_blank(self):
        # Past the recursion limit the stdlib parser raises RecursionError; one such
        # message must not stop the other messages' rows
        nested = leaf(b'text/plain', body=b'Plain text')
        for depth in range(sys.getrecursionlimit() + 200):
            nested = multipart(b'mixed', nested, boundary=b'B%d' % depth)
        files = self.folder(full_emlx=HEAD + nested)
        self.assertEqual(body_of(files), ('', '', ''))

    def test_only_messagedata_beside_the_envelope_index_is_read(self):
        found = ['/x/Mail/Envelope Index', '/x/Mail/MessageData/5/partial.emlx',
                 '/y/Mail/MessageData/5/1.emlxpart', '/x/Mail/MessageData/5/sub/1.emlxpart']
        folders = folders_of(found, '/x/Mail')
        self.assertEqual(list(folders), ['5'])
        self.assertEqual(list(folders['5']), ['partial.emlx'])


if __name__ == '__main__':
    unittest.main()
