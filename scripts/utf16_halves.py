"""Make text built from UTF-16 escapes storable."""

import codecs
import re

_PAIR = re.compile('[\ud800-\udbff][\udc00-\udfff]')

# Given as errors= to open(), so a UTF-8 file gets the text join_halves() makes.
HALVES = 'leapp.utf16_halves'


def join_halves(text):
    """Text with the two UTF-16 halves of one character joined, and a half on its own as '\\ud83d'.

    An escape such as '\\ud83d' stands for one UTF-16 unit, so an emoji is written as two. Neither
    the database nor the reports can hold a half.
    """
    text = _PAIR.sub(lambda pair: pair.group().encode('utf-16-le', 'surrogatepass').decode('utf-16-le'), text)
    return text.encode('utf-8', 'backslashreplace').decode('utf-8')


def storable(value):
    """The value itself, or join_halves() of a text that holds a half."""
    if isinstance(value, str) and not value.isascii():
        try:
            value.encode('utf-8')
        except UnicodeEncodeError:
            return join_halves(value)
    return value


def _write_halves(exc):
    """The bytes for the halves UTF-8 stopped at. Those side by side come in one call."""
    if not isinstance(exc, UnicodeEncodeError):
        raise exc
    return join_halves(exc.object[exc.start:exc.end]).encode('utf-8'), exc.end


codecs.register_error(HALVES, _write_halves)
