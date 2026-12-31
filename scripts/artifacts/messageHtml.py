"""Readable text of a chat message that its app stored as HTML.

Not an artifact: an artifact module imports readable_text(). The result is text and not
markup. In a message stored as HTML '&lt;script&gt;' comes out as '<script>', so the result has
to stay escaped wherever a report writes it: never name a column that holds it in html_columns.
"""
import re
from collections import Counter
from html import unescape
from html.parser import HTMLParser

from scripts.ilapfuncs import logfunc

# Tags whose name is not shown; a blockquote and a link get a label of their own below. Any
# other tag except img and br keeps its name: an app event is a row of tags of the app's own,
# whose values would run together.
_BLOCK = frozenset(
    'address article aside blockquote body caption center dd details div dl dt fieldset figcaption '
    'figure footer form h1 h2 h3 h4 h5 h6 head header hr html li main nav ol p pre section summary '
    'table tbody tfoot thead title tr ul'.split())
_INLINE = frozenset(
    'a abbr acronym b bdi bdo big cite code col colgroup data del dfn em font i ins kbd label mark '
    'nobr q s samp small span strike strong sub sup td th time tt u var wbr'.split())
_NO_END_TAG = frozenset(
    'area base br col embed hr img input link meta param source track wbr'.split())
_SPACES = re.compile(r'[ \t\r\n\f]+')
_MAX_RESTARTS = 100


class _Reader(HTMLParser):
    """Writes the text of the HTML it is fed to parts, which text() joins."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rawdata = ''           # what the parser was fed and has not read yet
        self.parts = []
        self.is_html = False
        self.item_types = []
        self._open = []             # (tag, position of its label in parts or None, label)
        self._open_tags = Counter()
        self._breaks = 0            # line breaks and a space owed before the next text
        self._space = False
        self._start = True          # nothing written yet, or nothing since a label other than a link opened

    def text(self):
        while self._open:
            self._close_last()
        return ''.join(self.parts).replace('\xa0', ' ').strip()

    # Writing

    def _separate(self):
        if not self._start:
            self.parts.append('\n' * self._breaks or ' ' * self._space)
        self._breaks, self._space = 0, False

    def _write(self, text):
        self._separate()
        self.parts.append(text)
        self._start = False

    def _label(self, label):
        """A bracketed label, kept apart from one that ends right before it."""
        if self.parts and self.parts[-1].endswith(']'):
            self._space = True
        self._write(label)

    def _new_line(self):
        self._breaks = self._breaks or 1

    # Tags

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get('itemtype'):
            self.item_types.append(attrs['itemtype'].rstrip('/').rpartition('/')[2])
        if tag == 'img':
            self.is_html = True
            name = _SPACES.sub(' ', attrs.get('alt') or attrs.get('title') or '').strip()
            self._label(f'[picture: {name}]' if name else '[picture, no name]')
            return
        if tag == 'br':
            self.is_html = True
            self._breaks += 1
            return
        if tag in _BLOCK:
            self._new_line()
        elif tag in ('td', 'th'):
            self._space = True
        if tag == 'a' and self._open_tags['a']:
            self.handle_endtag('a')     # a link cannot hold another one
        label = None
        if tag == 'blockquote':
            label = 'quoted'
        elif tag == 'a':
            label = (attrs.get('href') or '').strip()
        elif tag not in _BLOCK and tag not in _INLINE:
            name = self.get_starttag_text()[1:len(tag) + 1]     # tag is in lower case
            label = name, ''.join(f', {key}: {value}' if value else f', {key}' for key, value in attrs.items())
        if tag in _NO_END_TAG:
            if label:
                self._label(f'[{"".join(label)}]')
            return
        position = None
        if label:
            self._label('')
            position = len(self.parts) - 1
            self._start = tag != 'a'
        self._open.append((tag, position, label))
        self._open_tags[tag] += 1

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in _NO_END_TAG:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self._open_tags[tag]:
            self.is_html = True
            while self._open[-1][0] != tag:
                self._close_last()
            self._close_last()

    def _close_last(self):
        tag, position, label = self._open.pop()
        self._open_tags[tag] -= 1
        if tag in _BLOCK:
            self._new_line()
        if tag == 'td' or tag == 'th':
            self._space = True
        if position is None:
            return
        if tag == 'a':
            words = ''.join(self.parts[position:]).strip()
            address = label.removeprefix('mailto:')
            # 'https://host/' and 'https://host' are one address; further on a slash counts
            if address != words and (address.rstrip('/') != words.rstrip('/') or address.rstrip('/').count('/') != 2):
                self._space = self._space or bool(words)
                self._write(f'[link: {label}]')
            return
        name, details = ('quoted', ', no text') if tag == 'blockquote' else label
        if self._start:
            self.parts[position] = f'[{name}{details}]'
        else:
            self.parts[position] = f'[{name}: '
            self.parts.append(']')
        self._start = False
        self._breaks, self._space = int(tag == 'blockquote'), False

    # Text

    def handle_data(self, data):
        if self._open_tags['pre']:
            if data:
                self._write(data)
            return
        words = _SPACES.sub(' ', data)
        self._space = self._space or words.startswith(' ')
        if words.strip(' '):
            self._write(words.strip(' '))
            self._space = words.endswith(' ')

    def handle_comment(self, data):
        if data.strip():
            self._label(f'[comment: {_SPACES.sub(" ", data).strip()}]')

    def unknown_decl(self, data):
        self.handle_comment(data)

    def handle_pi(self, data):
        self.handle_comment(data)

    def read(self, stored):
        """Feed all of stored. The parser holds back a tag, a comment or a script that never
        ends, and what close() does with it differs between Python versions. So its '<' is
        written here as text and what follows is read again; the rest of a script is written."""
        self.feed(stored)
        for _ in range(_MAX_RESTARTS):
            rest, self.rawdata = self.rawdata, ''
            if self.cdata_elem or not rest.startswith('<'):
                break
            self.handle_data('<')
            self.feed(rest[1:])
        else:
            rest, self.rawdata = self.rawdata, ''
        self.handle_data(rest if self.cdata_elem else unescape(rest))


def readable_text(stored):
    """The text of a message stored as HTML; anything else is returned as it is, and so is HTML
    the parser could not read, with a line in the log.

    It counts as HTML when a tag in it is closed, or it has a <br> or an <img>. Text that only
    holds a character code such as &amp; is not changed: web addresses hold them too.
    """
    if not isinstance(stored, str) or '<' not in stored:
        return stored
    reader = _Reader()
    try:
        reader.read(stored)
        text = reader.text()
    except (AssertionError, IndexError, ValueError) as ex:
        logfunc(f'A message was left as stored, its HTML could not be read: {type(ex).__name__}')
        return stored
    if not reader.is_html:
        return stored
    return text or f'[{", ".join(["no text", *dict.fromkeys(reader.item_types)])}]'
