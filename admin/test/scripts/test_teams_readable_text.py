"""Teams messages through the real report writers: hostile HTML must reach a report as text only.

All messages, names and addresses are invented.
"""
import csv
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts import lavafuncs  # noqa: E402
from scripts.artifacts import teams  # noqa: E402
from scripts.context import Context  # noqa: E402

HOSTILE = [
    '<p>w</p><script>alert(1)</script>',
    '<div><img src="https://h.example/i" onerror="alert(1)"></div>',
    '<div><a href="javascript:alert(1)">go</a></div>',
    '<p>&lt;script src="https://h.example/s"&gt;&lt;/script&gt;</p>',
    '<p>&lt;img src=https://h.example/i onerror=alert(1)&gt;</p>',
    '<p>&lt;/td&gt;&lt;/table&gt;&lt;a href="https://h.example/a"&gt;x&lt;/a&gt;</p>',
    '<iframe src="https://h.example/f" onload="alert(1)"></iframe>',
    '<p title=\'"><script>alert(1)</script>\'>w</p>',
    '<p>&amp;lt;script&amp;gt;alert(1)&amp;lt;/script&amp;gt;</p>',
    '<img alt="&lt;svg onload=alert(1)&gt;">',
    '<p>a</p><img src="https://h.example/i"',
    '<script src="https://h.example/s">',
]
# The page writes a <br> for a line break of the text: two of the messages above have one
HARMLESS = ['a<br>b'] * 2 + ['<p>message</p>'] * (len(HOSTILE) - 2)


class Page(HTMLParser):
    """Counts the elements of a page and collects its attributes and the cells of its rows."""

    def __init__(self, path):
        super().__init__()
        self.elements = Counter()
        self.attributes = Counter()
        self.rows = []
        self.feed(path.read_text(encoding='utf-8'))

    def handle_starttag(self, tag, attrs):
        self.elements[tag] += 1
        self.attributes.update((tag, name, value) for name, value in attrs)
        if tag == 'tr':
            self.rows.append([])
        elif tag == 'td':
            self.rows[-1].append('')

    def handle_data(self, data):
        if self.rows and self.rows[-1]:
            self.rows[-1][-1] += data


class TeamsReport(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.addCleanup(Context.clear)

    def run_teams(self, name, messages, base_type='richtext', content_type='html'):
        """Output folder of a run of the artifact, with its wrapper, over these messages."""
        output = self.root / name
        database = output / ('data/private/var/mobile/Containers/Shared/AppGroup/A/SkypeSpacesDogfood/B/'
                             'SkypeSpacesDogfood.sqlite')
        report = output / '_HTML/Messaging'
        database.parent.mkdir(parents=True)
        report.mkdir(parents=True)
        db = sqlite3.connect(database)
        db.execute('CREATE TABLE ZTHREAD (ZTHREADTOPIC, ZTSID)')
        db.execute('CREATE TABLE ZSMESSAGE (ZARRIVALTIME, ZIMDISPLAYNAME, ZCONTENT, ZFROM, ZTHREADID, ZTHREADTYPE, '
                   'ZTS_MESSAGEBASETYPE, ZTS_MESSAGECONTENTTYPE, ZTS_ISSENTBYME)')
        db.executemany("INSERT INTO ZSMESSAGE VALUES (?, 'Ada', ?, '8:a', 't1', 'chat', ?, ?, 0)",
                       [(number, text, base_type, content_type) for number, text in enumerate(messages, 1)])
        db.commit()
        db.close()
        lavafuncs.initialize_lava(str(output), str(output), 'fs')
        try:
            Context.set_data_folder(str(output / 'data'))
            # The wrapper takes what the main script passes, not the context of the artifact
            teams.teamsMessages([str(database)], str(report), None, False, 'UTC')  # pylint: disable=too-many-function-args
            lavafuncs.lava_db.commit()
        finally:
            lavafuncs.lava_db.close()
            lavafuncs.lava_db = lavafuncs.lava_data = lavafuncs.lava_db_path = None
        return output

    def test_no_column_of_the_artifact_skips_the_escaping(self):
        self.assertNotIn('html_columns', teams.__artifacts_v2__['teamsMessages'])

    def test_a_hostile_message_is_only_text_in_the_report(self):
        hostile, harmless = self.run_teams('hostile', HOSTILE), self.run_teams('harmless', HARMLESS)
        pages = [next((output / '_HTML').rglob('*.temphtml')) for output in (hostile, harmless)]
        hostile_page, harmless_page = Page(pages[0]), Page(pages[1])
        self.assertEqual(hostile_page.elements, harmless_page.elements)
        self.assertEqual(hostile_page.attributes, harmless_page.attributes)
        rows = [row for row in hostile_page.rows if row]
        self.assertEqual([row[6] for row in rows], HOSTILE)
        self.assertEqual(rows[3][4], '<script src="https://h.example/s"></script>')

    def test_every_output_holds_both_texts(self):
        output = self.run_teams('hostile', HOSTILE)
        with sqlite3.connect(output / '_lava_artifacts.db') as db:
            lava = db.execute('SELECT message, raw_message FROM teamsmessages ORDER BY rowid').fetchall()
        with next((output / '_TSV Exports').glob('*.tsv')).open(encoding='utf-8-sig', newline='') as tsv:
            exported = [(row['Message'], row['Raw Message']) for row in csv.DictReader(tsv, delimiter='\t')]
        with sqlite3.connect(output / '_Timeline/tl.db') as db:
            timeline = [json.loads(row[0]) for row in db.execute('SELECT datalist FROM data ORDER BY rowid')]
        self.assertEqual([row[1] for row in lava], HOSTILE)
        self.assertEqual(exported, lava)
        self.assertEqual([(row['Message'], row['Raw Message']) for row in timeline], lava)
        self.assertTrue(all(row[0] for row in lava))

    def test_a_tag_typed_in_a_message_of_type_text_is_kept(self):
        typed = ['Use <b>bold</b> or <br>', 'Rock &amp; Roll', '<script>alert(1)</script>']
        output = self.run_teams('typed', typed, 'text', 'text')
        with sqlite3.connect(output / '_lava_artifacts.db') as db:
            lava = db.execute('SELECT message, raw_message FROM teamsmessages ORDER BY rowid').fetchall()
        self.assertEqual(lava, [(text, text) for text in typed])
        page = Page(next((output / '_HTML').rglob('*.temphtml')))
        self.assertEqual([row[4] for row in page.rows if row], typed)


if __name__ == '__main__':
    unittest.main()
