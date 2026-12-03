"""Chromium Web Visits: visit_source, the stored transition and core type 6."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import chrome  # pylint: disable=wrong-import-position

CHAIN_END = 0x20000000
UNNAMED_BIT = 0x00400000


def make_history(root, with_source_table):
    path = root / 'Library/Application Support/Google/Chrome/Default/History'
    path.parent.mkdir(parents=True)
    db = sqlite3.connect(path)
    db.execute('create table urls(id integer primary key, url, title)')
    db.execute('create table visits(id integer primary key, url, visit_time, visit_duration, '
               'transition, from_visit)')
    db.execute("insert into urls values(1, 'https://fixture/one', 'one')")
    if with_source_table:
        db.execute('create table visit_source(id integer primary key, source integer not null)')
    return path, db


def run(root, path):
    context = SimpleNamespace(get_files_found=lambda: [str(path)],
                              get_report_folder=lambda: str(root / 'report'))
    (root / 'report').mkdir()
    inserted = []
    with mock.patch.object(chrome, 'lava_process_artifact', return_value=('t', [], {})), \
         mock.patch.object(chrome, 'lava_insert_sqlite_data',
                           side_effect=lambda *a, **k: inserted.append(a[1])):
        headers, rows, _ = chrome.chromeWebVisits.__wrapped__(context)
    return headers, rows, inserted


class WebVisitsSourceTest(unittest.TestCase):
    def test_visit_source_names_and_missing_row(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            path, db = make_history(root, True)
            sources = {1: None, 2: 0, 3: 1, 4: 2, 5: 3, 6: 4, 7: 5, 8: 6, 9: 7, 10: 8, 11: -1, 12: 'text'}
            for visit_id, source in sources.items():
                db.execute('insert into visits values(?, 1, ?, 0, ?, 0)',
                           (visit_id, 13344473600000000 + visit_id * 1000000, CHAIN_END))
                if source is not None:
                    db.execute('insert into visit_source values(?, ?)', (visit_id, source))
            db.execute('insert into visit_source values(99, 0)')
            db.commit()
            db.close()
            headers, rows, inserted = run(root, path)
            self.assertEqual(headers[7], 'Visit Source')
            self.assertEqual(len(rows), len(sources))
            self.assertEqual([r[7] for r in rows], [r[7] for r in inserted[0]])
            got = [r[7] for r in sorted(rows, key=lambda r: r[0])]
            self.assertEqual(got, ['BROWSED (no visit_source row)', 'SYNCED (0)', 'BROWSED (1)',
                                   'EXTENSION (2)', 'FIREFOX_IMPORTED (3)', 'IE_IMPORTED (4)',
                                   'SAFARI_IMPORTED (5)', 'ACTOR (6)', 'OS_MIGRATION_IMPORTED (7)',
                                   'unknown (8)', 'unknown (-1)', 'text'])

    def test_no_visit_source_table_and_stored_transition(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            path, db = make_history(root, False)
            server_redirect_6 = (6 | 0x80000000) - (1 << 32)  # stored signed, as Chromium binds it
            transitions = [6 | CHAIN_END, 42 | CHAIN_END, 1 | UNNAMED_BIT, server_redirect_6]
            for visit_id, transition in enumerate(transitions, 1):
                db.execute('insert into visits values(?, 1, ?, 0, ?, 0)',
                           (visit_id, 13344473600000000 + visit_id * 1000000, transition))
            db.commit()
            db.close()
            headers, rows, _ = run(root, path)
            self.assertEqual(headers[4:8], ['Transition (As Stored)', 'Transition Type',
                                            'Qualifier(s)', 'Visit Source'])
            rows = sorted(rows, key=lambda r: r[0])
            self.assertEqual([r[4] for r in rows], transitions)
            self.assertLess(rows[3][4], 0)
            self.assertEqual([r[5] for r in rows], ['AUTO_TOPLEVEL', None, 'TYPED', 'AUTO_TOPLEVEL'])
            self.assertEqual([r[6] for r in rows], ['CHAIN_END', 'CHAIN_END', '',
                                                    'SERVER_REDIRECT, IS_REDIRECT_MASK'])
            self.assertTrue(all(r[7] == '' for r in rows))


if __name__ == '__main__':
    unittest.main()
