"""The readable text made from a chat message stored as HTML. All messages are invented."""
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import messageHtml  # noqa: E402
from scripts.artifacts.messageHtml import readable_text  # noqa: E402

TYPE = 'http://schema.example/'
MESSAGE = (f'<div>\n<blockquote itemtype="{TYPE}Reply"><strong>w1 w2</strong><span itemid="7"></span>\n<p>w3&nbsp;w4</p>\n'
           '</blockquote>\n<p>w5 <b>w6</b> <at id="0">w7</at> <a href="https://h.example/x">w8</a></p><br><p>w9 &amp; w10'
           '<img alt="smile" src="https://h.example/i"></p><event><time>w11</time><who>w12</who></event></div>')


class ReadableText(unittest.TestCase):
    def check(self, *pairs):
        for stored, expected in pairs:
            with self.subTest(stored):
                self.assertEqual(readable_text(stored), expected)

    def test_text_without_html_is_returned_as_it_is(self):
        for stored in (None, '', ' ', 5, b'<p>a</p>', 'a\n\n  b', 'Rock &amp; Roll', 'https://h.example/?a=1&amp;b=2',
                       'a<b and c>d', 'if a < b && c > d', 'List<String> names', '</p>', '<3', '&lt;p&gt;a&lt;/p&gt;'):
            with self.subTest(stored):
                self.assertIs(readable_text(stored), stored)

    def test_tags_characters_and_line_breaks(self):
        self.check(
            ('<div><p>Yes, five&nbsp;minutes</p></div>', 'Yes, five minutes'),
            ('<p>it&#39;s &lt;b&gt; &amp;amp;</p>', "it's <b> &amp;"),
            ('<div>\n  <div>a\n b</div>\n</div>', 'a b'),
            ('<p>a</p>\n<p>b</p>', 'a\nb'), ('a<br>b<br/><br>c', 'a\nb\n\nc'), ('<b>a</b>b <i>c</i>', 'ab c'),
            ('<ul><li>a</li><li>b</li></ul>', 'a\nb'), ('<table><tr><td>1</td><td>2</td></tr></table>', '1 2'),
            ('<pre>a\n  b</pre>', 'a\n  b'), ('<p style="display:none">hidden</p>', 'hidden'))

    def test_pictures_quotes_and_links(self):
        self.check(
            ('<p>ok <img alt="Smile" src="https://h.example/i"></p>', 'ok [picture: Smile]'),
            ('<div><img src="https://h.example/i"></div>', '[picture, no name]'),
            ('<img alt="" title="Wave">', '[picture: Wave]'),
            ('<blockquote><strong>Ben</strong><p>Leave it</p></blockquote><p>No</p>', '[quoted: Ben\nLeave it]\nNo'),
            ('<p>x</p><blockquote></blockquote>', 'x\n[quoted, no text]'),
            ('see <a href="https://h.example/x">here</a>.', 'see here [link: https://h.example/x].'),
            ('<a href="https://h.example/">https://h.example</a>', 'https://h.example'),
            ('<a href="https://h.example/pay/">https://h.example/pay</a>',
             'https://h.example/pay [link: https://h.example/pay/]'),
            ('<a href="mailto:a@h.example">a@h.example</a>', 'a@h.example'),
            ('<a href="https://h.example/x"></a>', '[link: https://h.example/x]'),
            ('<a>here</a>', 'here'))

    def test_an_unknown_tag_keeps_its_name(self):
        self.check(
            ('<addmember><eventtime>17</eventtime><target>8:a</target><info><id>b</id></info></addmember>',
             '[addmember: [eventtime: 17] [target: 8:a] [info: [id: b]]]'),
            ('<p>Hi <at id="0">Bob</at>!</p>', 'Hi [at: Bob]!'),
            ('<addMember><rosterVersion>5</rosterVersion></addMember>', '[addMember: [rosterVersion: 5]]'),
            ('<p>a</p><system/>', 'a\n[system]'),
            ('<p>a</p><card type="x" new></card>', 'a\n[card, type: x, new]'),
            ('<p>a</p><style>p {}</style><!-- note -->', 'a\n[style: p {}] [comment: note]'))

    def test_a_message_never_becomes_empty(self):
        self.check(
            (f'<div> <span itemscope itemtype="{TYPE}Extension"></span> </div>', '[no text, Extension]'),
            ('<div></div>', '[no text]'), ('<p>&nbsp;</p>', '[no text]'), ('<br>', '[no text]'))

    def test_what_is_not_text_is_named_and_stays_text(self):
        self.check(
            ('<script>alert("a<b")</script>', '[script: alert("a<b")]'),
            ('<p>x</p><img src=x onerror=alert(1)>', 'x\n[picture, no name]'),
            ('<a href="javascript:alert(1)">go</a>', 'go [link: javascript:alert(1)]'),
            ('<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>', '<script>alert(1)</script>'),
            ('<iframe src="https://h.example/f"></iframe>', '[iframe, src: https://h.example/f]'))

    def test_damaged_html_loses_no_text(self):
        self.check(
            ('<p>a</p>b <img alt="w1</p><p>w2</p>', 'a\nb <img alt="w1\nw2'),
            ('<p>a</p><!-- w1 <b>w2</b>', 'a\n<!-- w1 w2'),
            ('<p>a</p><script>w1 <p>w2', 'a\n[script: w1 <p>w2]'),
            ('<p>a</p>b & c &am', 'a\nb & c &am'), ('<p>a</p>b <', 'a\nb <'),
            ('<p>a</p><![w1', 'a\n<![w1'),
            ('<b>a</i> b</b> c</b>', 'a b c'), ('<p><String> w1</p><p>w2</p>', '[String: w1]\nw2'))

    def test_every_word_is_kept_wherever_the_message_is_cut(self):
        words = [f'w{number}' for number in range(1, 13)]
        for end in range(len(MESSAGE) + 1):
            cut = MESSAGE[:end]
            text = readable_text(cut)
            self.assertTrue(text or not cut)
            for word in words:
                if f'{word}<' in cut or f'{word} ' in cut or f'{word}&' in cut:
                    self.assertIn(word, text)

    def test_many_tags_that_never_end(self):
        text = readable_text('<p>a</p>' + '<b "' * 2000 + 'w1')
        self.assertTrue(text.endswith('w1'))
        self.assertIn('b', readable_text('<div>' * 20000 + 'b' + '</div>' * 20000))

    def test_html_the_parser_refuses_is_left_as_stored(self):
        with mock.patch.object(messageHtml.HTMLParser, 'feed', side_effect=AssertionError), \
                mock.patch.object(messageHtml, 'logfunc') as log:
            self.assertEqual(readable_text('<p>secret</p>'), '<p>secret</p>')
        self.assertNotIn('secret', log.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
