"""Apple Podcasts Episodes on a constructed store: stored 0 dates, Show Title, absent columns."""
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import applePodcasts

# 2021-06-01 00:00:00 UTC as Cocoa seconds.
COCOA_TIME = 1622505600 - 978307200
EXPECTED = datetime(2021, 6, 1, tzinfo=timezone.utc)

EPISODE_COLUMNS = ('ZIMPORTDATE', 'ZMETADATATIMESTAMP', 'ZLASTDATEPLAYED', 'ZPLAYSTATELASTMODIFIEDDATE',
                   'ZDOWNLOADDATE', 'ZPLAYCOUNT', 'ZPODCAST', 'ZAUTHOR', 'ZTITLE', 'ZITUNESSUBTITLE',
                   'ZASSETURL', 'ZWEBPAGEURL', 'ZDURATION', 'ZBYTESIZE', 'ZPLAYSTATE')
# The columns issue #2192 reports missing on iOS 27.
IOS27_ABSENT = ('ZDOWNLOADDATE', 'ZASSETURL', 'ZITUNESSUBTITLE', 'ZDURATION')


def run(episodes, absent=()):
    """Build MTLibrary.sqlite from episode dicts and return {title: {header: value}}."""
    columns = [c for c in EPISODE_COLUMNS if c not in absent]
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / 'MTLibrary.sqlite'
        conn = sqlite3.connect(db)
        with conn:
            conn.execute('CREATE TABLE ZMTPODCAST (Z_PK INTEGER PRIMARY KEY, ZTITLE VARCHAR)')
            conn.executemany('INSERT INTO ZMTPODCAST VALUES (?, ?)', [(1, 'Show One'), (2, 'Show Two')])
            conn.execute(f"CREATE TABLE ZMTEPISODE (Z_PK INTEGER PRIMARY KEY, {', '.join(columns)})")
            marks = ', '.join('?' for _ in columns)
            for episode in episodes:
                conn.execute(f"INSERT INTO ZMTEPISODE ({', '.join(columns)}) VALUES ({marks})",
                             [episode.get(c) for c in columns])
        conn.close()
        context = SimpleNamespace(get_files_found=lambda: [str(db)],
                                  get_relative_path=lambda p: Path(p).name)
        headers, rows, _ = applePodcasts.get_applePodcastsEpisodes.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    result = {row[names.index('Title')]: dict(zip(names, row)) for row in rows}
    assert len(result) == len(rows), 'episode titles must be unique'
    return result


class TestApplePodcastsEpisodes(unittest.TestCase):
    def test_stored_zero_dates_are_blank(self):
        rows = run([
            {'ZTITLE': 'zero import', 'ZIMPORTDATE': 0, 'ZDOWNLOADDATE': COCOA_TIME},
            {'ZTITLE': 'zero download', 'ZIMPORTDATE': COCOA_TIME, 'ZDOWNLOADDATE': 0},
        ])
        dates = {title: (row['Import Date'], row['Download Date']) for title, row in rows.items()}
        self.assertEqual(dates, {'zero import': (None, EXPECTED), 'zero download': (EXPECTED, None)})

    def test_show_title_follows_the_podcast_link(self):
        rows = run([
            {'ZTITLE': 'first', 'ZPODCAST': 2},
            {'ZTITLE': 'second', 'ZPODCAST': 1},
            {'ZTITLE': 'no such show', 'ZPODCAST': 99},
            {'ZTITLE': 'no link', 'ZPODCAST': None},
        ])
        self.assertEqual({title: row.get('Show Title', 'no column') for title, row in rows.items()},
                         {'first': 'Show Two', 'second': 'Show One', 'no such show': None, 'no link': None})

    def test_store_without_the_ios27_columns_still_returns_every_row(self):
        episodes = [{'ZTITLE': f'episode {i}', 'ZIMPORTDATE': COCOA_TIME, 'ZDOWNLOADDATE': COCOA_TIME,
                     'ZASSETURL': 'file:///a', 'ZITUNESSUBTITLE': 'subtitle', 'ZDURATION': 60.0,
                     'ZBYTESIZE': 10, 'ZPODCAST': 1} for i in range(3)]
        blanked = ('Download Date', 'Asset URL', 'Subtitle', 'Duration')
        full = run(episodes)
        reduced = run(episodes, absent=IOS27_ABSENT)
        self.assertEqual(sorted(reduced), ['episode 0', 'episode 1', 'episode 2'])
        for title, row in reduced.items():
            self.assertEqual({name: row[name] for name in blanked}, dict.fromkeys(blanked))
            self.assertNotIn(None, [full[title][name] for name in blanked])
            # Every other column reads the same as on the full store.
            self.assertEqual({k: v for k, v in row.items() if k not in blanked},
                             {k: v for k, v in full[title].items() if k not in blanked})


if __name__ == '__main__':
    unittest.main()
