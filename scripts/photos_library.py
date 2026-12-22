"""Which photo library a Photos.sqlite belongs to, from its path inside the extraction."""
import re

_LIBRARIES = (
    ('Syndication', re.compile(r'/Syndication\.photoslibrary/database/Photos\.sqlite$')),
    ('GenerativePlayground',
     re.compile(r'/com\.apple\.GenerativePlayground/[^/]+\.photoslibrary/database/Photos\.sqlite$')),
)


def library_label(evidence_path):
    """Syndication, GenerativePlayground, or Main for any other Photos.sqlite.

    evidence_path is the path inside the extraction. The staged path also holds the examiner's own
    folder names. Only the end of the path names the library, so an ancestor folder whose name
    merely contains one of these words does not.
    """
    path = '/' + str(evidence_path).replace('\\', '/').lstrip('/')
    return next((label for label, pattern in _LIBRARIES if pattern.search(path)), 'Main')
