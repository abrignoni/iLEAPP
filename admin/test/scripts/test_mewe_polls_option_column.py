"""MeWe - Polls on constructed stores: the option-to-poll column missing or renumbered."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import meWe

OPTION_HEADERS = ('Options', 'Option Votes', 'Options Flagged ZISSELECTED', 'Option Count')


def run(option_column):
    """Two polls of two and one options; returns ({question: row dict}, log lines)."""
    link = f', {option_column} INTEGER' if option_column else ''
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / 'sgrouplesdb.sqlite'
        conn = sqlite3.connect(db)
        with conn:
            conn.execute('CREATE TABLE ZPOLL (Z_PK INTEGER PRIMARY KEY, ZQUESTION, ZISCLOSED, ZENDDATE)')
            conn.execute('CREATE TABLE ZPOST (Z_PK INTEGER PRIMARY KEY, ZPOLL, ZPOSTID, ZUSERID, ZCREATIONDATE)')
            conn.execute('CREATE TABLE ZPOLLOPTION (Z_PK INTEGER PRIMARY KEY, ZTEXT, ZVOTES, '
                         f'ZISSELECTED{link})')
            conn.executemany('INSERT INTO ZPOLL (Z_PK, ZQUESTION) VALUES (?, ?)', [(1, 'first'), (2, 'second')])
            for poll, text, votes, selected in ((2, 'only', 5, 0), (1, 'yes', 3, 1), (1, 'no', 4, 0)):
                values = (text, votes, selected) + ((poll,) if option_column else ())
                names = 'ZTEXT, ZVOTES, ZISSELECTED' + (f', {option_column}' if option_column else '')
                marks = ', '.join('?' for _ in values)
                conn.execute(f'INSERT INTO ZPOLLOPTION ({names}) VALUES ({marks})', values)
        conn.close()
        context = SimpleNamespace(get_files_found=lambda: [str(db)])
        with mock.patch.object(meWe, 'logfunc') as log:
            headers, rows, _ = meWe.meWePolls.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    polls = {row[names.index('Question')]: dict(zip(names, row)) for row in rows}
    return polls, [call.args[0] for call in log.call_args_list]


class TestMeWePollsOptionColumn(unittest.TestCase):
    def test_no_option_column_keeps_the_polls_with_blank_options(self):
        polls, log = run(None)
        self.assertEqual({question: [row[name] for name in OPTION_HEADERS] for question, row in polls.items()},
                         {'first': [None] * 4, 'second': [None] * 4})
        self.assertEqual(log, ['MeWe - Polls: no Z<number>OPTIONS column in ZPOLLOPTION; '
                               'poll options are not reported'])

    def test_option_column_under_another_number_still_resolves(self):
        for column in ('Z29OPTIONS', 'Z31OPTIONS'):
            with self.subTest(column):
                polls, log = run(column)
                # GROUP_CONCAT promises no order, so text and votes are compared as pairs.
                pairs = {question: sorted(zip(row['Options'].split(' | '), row['Option Votes'].split(' | ')))
                         for question, row in polls.items()}
                self.assertEqual(pairs, {'first': [('no', '4'), ('yes', '3')], 'second': [('only', '5')]})
                self.assertEqual({question: (row['Options Flagged ZISSELECTED'], row['Option Count'])
                                  for question, row in polls.items()},
                                 {'first': ('yes', 2), 'second': (None, 1)})
                self.assertEqual(log, [])


if __name__ == '__main__':
    unittest.main()
