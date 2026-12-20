"""Slack on constructed stores: a stored 0 time is blank, not the Unix zero point."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import slack

# 2020-01-02 03:04:05 UTC as Unix seconds.
UNIX_TIME = 1577934245
EXPECTED = '2020-01-02 03:04:05'

MAIN_DB_TABLES = {
    'ZSLKMESSAGE': 'ZTIMESTAMP TIMESTAMP, ZUSERID VARCHAR, ZTEXT VARCHAR, ZFILEIDS VARCHAR, ZCHANNELID VARCHAR',
    'ZSLKBASECHANNEL': ('ZNAME VARCHAR, ZTSID VARCHAR, ZTSID1 VARCHAR, ZCREATED TIMESTAMP, '
                        'ZPURPOSELASTSET TIMESTAMP, ZTOPICLASTSET TIMESTAMP, ZLATEST TIMESTAMP, '
                        'ZUSERID VARCHAR, ZCREATORID VARCHAR, ZPURPOSECREATORID VARCHAR, '
                        'ZPURPOSETEXT VARCHAR, ZTOPICCREATORID VARCHAR, ZTOPICTEXT VARCHAR'),
    'ZSLKCOREDATAUSER': 'ZTSID VARCHAR, ZREALNAME VARCHAR',
    'ZSLKFILE': ('ZTSID VARCHAR, ZMODESTRING VARCHAR, ZTITLE VARCHAR, ZTYPESTRING VARCHAR, '
                 'ZTIMESTAMP TIMESTAMP, ZPREVIEW VARCHAR, ZSIZE INTEGER, '
                 'ZPRIVATEDOWNLOADURL VARCHAR, ZPERMALINKURL VARCHAR'),
}
MODEL_DB_TABLES = {
    'ZCOREDATAMESSAGE': 'ZTIMESTAMP TIMESTAMP, ZUSERID VARCHAR, ZCONVERSATIONID VARCHAR, ZTEXT VARCHAR',
    'ZCOREDATAUSER': 'ZTSID VARCHAR, ZISME INTEGER, ZREALNAME VARCHAR',
    'ZCOREDATACONVERSATION': ('ZTSID VARCHAR, ZNAME VARCHAR, ZCONTEXTTEAMID VARCHAR, ZCREATED TIMESTAMP, '
                              'ZFIRSTMESSAGETIMESTAMP TIMESTAMP, ZCREATORID VARCHAR, ZIMUSERID VARCHAR, '
                              'ZPURPOSETEXT VARCHAR, ZTYPE INTEGER'),
}


def make_db(path, tables, inserts):
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    with conn:
        for name, columns in tables.items():
            conn.execute(f'CREATE TABLE {name} (Z_PK INTEGER PRIMARY KEY, {columns})')
        for sql, values in inserts:
            conn.execute(sql, values)
    conn.close()


def run(function, root, db):
    context = SimpleNamespace(get_files_found=lambda: [str(db)],
                              get_relative_path=lambda p: str(Path(p).relative_to(root)))
    return function.__wrapped__(context)


def main_db_inserts(time):
    return [
        ('INSERT INTO ZSLKCOREDATAUSER (ZTSID, ZREALNAME) VALUES (?, ?)', ('U1', 'User')),
        ('INSERT INTO ZSLKBASECHANNEL (ZNAME, ZTSID, ZCREATED, ZPURPOSELASTSET, ZTOPICLASTSET, ZLATEST) '
         'VALUES (?, ?, ?, ?, ?, ?)', ('general', 'C1', time, time, time, time)),
        ('INSERT INTO ZSLKMESSAGE (ZTIMESTAMP, ZUSERID, ZTEXT, ZFILEIDS, ZCHANNELID) VALUES (?, ?, ?, ?, ?)',
         (time, 'U1', 'text', '["F1"]', 'C1')),
        ('INSERT INTO ZSLKFILE (ZTSID, ZTIMESTAMP) VALUES (?, ?)', ('F1', time)),
    ]


def model_db_inserts(time):
    return [
        ('INSERT INTO ZCOREDATAUSER (ZTSID, ZISME, ZREALNAME) VALUES (?, ?, ?)', ('U1', 1, 'User')),
        ('INSERT INTO ZCOREDATACONVERSATION (ZTSID, ZNAME, ZCREATED, ZFIRSTMESSAGETIMESTAMP, ZTYPE) '
         'VALUES (?, ?, ?, ?, ?)', ('C1', 'general', time, time, 0)),
        ('INSERT INTO ZCOREDATAMESSAGE (ZTIMESTAMP, ZUSERID, ZCONVERSATIONID, ZTEXT) VALUES (?, ?, ?, ?)',
         (time, 'U1', 'C1', 'text')),
    ]


def time_cells(headers, rows):
    """Every cell under a datetime header, in row order."""
    columns = [i for i, h in enumerate(headers) if isinstance(h, tuple) and h[1] == 'datetime']
    return [row[i] for row in rows for i in columns]


class TestSlackZeroTimes(unittest.TestCase):
    def times(self, time, inserts_for, tables, db_name):
        """Run every Slack artifact that reads db_name and return its time cells."""
        functions = ((slack.slackMessages, slack.slackAttachments, slack.slackChannels)
                     if db_name == 'main_db' else (slack.slackModelMessages, slack.slackModelChannels))
        cells = {}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = 'ModelDatabase' if db_name == 'db.sqlite' else 'Workspace'
            db = root / 'Slack' / folder / db_name
            make_db(db, tables, inserts_for(time))
            for function in functions:
                headers, rows, _ = run(function, root, db)
                self.assertEqual(len(rows), 1, function.__name__)
                cells[function.__name__] = time_cells(headers, rows)
        return cells

    def test_zero_is_blank_in_every_main_db_time_column(self):
        cells = self.times(0, main_db_inserts, MAIN_DB_TABLES, 'main_db')
        self.assertEqual(cells, {'slackMessages': [None], 'slackAttachments': [None, None],
                                 'slackChannels': [None, None, None, None]})

    def test_zero_is_blank_in_every_model_db_time_column(self):
        cells = self.times(0, model_db_inserts, MODEL_DB_TABLES, 'db.sqlite')
        self.assertEqual(cells, {'slackModelMessages': [None], 'slackModelChannels': [None, None]})

    def test_nonzero_time_is_still_converted(self):
        main = self.times(UNIX_TIME, main_db_inserts, MAIN_DB_TABLES, 'main_db')
        model = self.times(UNIX_TIME, model_db_inserts, MODEL_DB_TABLES, 'db.sqlite')
        self.assertEqual({c for cells in (*main.values(), *model.values()) for c in cells}, {EXPECTED})

    def test_text_zero_in_a_timestamp_column_is_stored_as_a_number_and_is_blank(self):
        # A TIMESTAMP column has numeric affinity, so a text '0' is stored as the number 0.
        cells = self.times('0', model_db_inserts, MODEL_DB_TABLES, 'db.sqlite')
        self.assertEqual(cells, {'slackModelMessages': [None], 'slackModelChannels': [None, None]})

    def test_text_zero_in_an_untyped_column_is_not_caught(self):
        # Records today's behaviour: NULLIF compares the text '0' with the number 0 and
        # they differ, so a column with no numeric affinity gives the Unix zero point.
        tables = dict(MODEL_DB_TABLES, ZCOREDATAMESSAGE='ZTIMESTAMP, ZUSERID, ZCONVERSATIONID, ZTEXT')
        cells = self.times('0', model_db_inserts, tables, 'db.sqlite')
        self.assertEqual(cells['slackModelMessages'], ['1970-01-01 00:00:00'])


if __name__ == '__main__':
    unittest.main()
