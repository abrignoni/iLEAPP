"""Message text and names are shown as text on the threaded messages page."""
import ast
import json
import unittest

import pandas as pd

from scripts.chat_rendering import integrateAtt, js, render_chat

MARKUP = '</script><script>x()</script><img src=x onerror=y()> 1 < 2 & "q"'


def _payload(page):
    line = next(l for l in page.splitlines() if l.strip().startswith('var json = '))
    return json.loads(ast.literal_eval(line.strip()[len('var json = '):].rstrip(';')))


class ChatPageEscapingTests(unittest.TestCase):

    def _page(self, name, message):
        return render_chat(pd.DataFrame([{
            'data-name': name, 'data-time': pd.Timestamp('2026-01-01'), 'from_me': 0,
            'message': message, 'content-type': None, 'file-path': None}]))

    def test_message_text_is_escaped(self):
        page = self._page('Pat', MARKUP)
        body = _payload(page)['Pat']['0']['body_to_render']
        self.assertEqual(body, '&lt;/script&gt;&lt;script&gt;x()&lt;/script&gt;&lt;img src=x '
                               'onerror=y()&gt; 1 &lt; 2 &amp; &quot;q&quot;')

    def test_no_value_can_close_the_script_tag(self):
        page = self._page(MARKUP, MARKUP)
        self.assertEqual(page.count('</script>'), 2)  # the data block and the page code
        self.assertEqual(list(_payload(page)), [MARKUP])

    def test_names_are_escaped_where_the_page_writes_them(self):
        self.assertIn('res += escapeHtml(name);', js)
        self.assertEqual(js.count('res += escapeHtml(list[p]);'), 2)
        self.assertIn('$("#chat-with").text(name);', js)

    def test_attachment_values_are_escaped(self):
        for kind in ('image', 'audio', 'video', 'application'):
            body = integrateAtt({'file-path': 'media/a".pdf', 'content-type': kind + '/"><b>',
                                 'message': '<i>'})
            self.assertTrue(body.startswith('&lt;i&gt;'), body)
            self.assertNotIn('<b>', body)
            self.assertNotIn('a".pdf', body)

    def test_a_missing_message_is_blank(self):
        self.assertEqual(integrateAtt({'file-path': None, 'content-type': None,
                                       'message': None}), '')


if __name__ == '__main__':
    unittest.main()
