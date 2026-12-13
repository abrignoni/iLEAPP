"""Pin the reader of chromeVisitAnnotations on synthetic History databases.

The tables are built with the CREATE TABLE statements of
components/history/core/browser/visit_annotations_database.cc and visited_link_database.cc at
chromium 4481a926e7a0232eef1826357fedf6ea61f945f2.
"""
import datetime
import pathlib
import sqlite3
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts.chrome import read_visit_annotations

UTC = datetime.timezone.utc
# 2026-05-17 04:03:27 UTC as microseconds since 1601-01-01.
MICROS = 13423464207000000
WHEN = datetime.datetime(2026, 5, 17, 4, 3, 27, tzinfo=UTC)

_SCHEMA = '''
    CREATE TABLE urls(id INTEGER PRIMARY KEY AUTOINCREMENT, url LONGVARCHAR, title LONGVARCHAR,
        visit_count INTEGER DEFAULT 0 NOT NULL, typed_count INTEGER DEFAULT 0 NOT NULL,
        last_visit_time INTEGER NOT NULL, hidden INTEGER DEFAULT 0 NOT NULL);
    CREATE TABLE visits(id INTEGER PRIMARY KEY AUTOINCREMENT, url INTEGER NOT NULL,
        visit_time INTEGER NOT NULL);
    CREATE TABLE content_annotations(visit_id INTEGER PRIMARY KEY, visibility_score NUMERIC,
        floc_protected_score NUMERIC, categories VARCHAR, page_topics_model_version INTEGER,
        annotation_flags INTEGER NOT NULL, entities VARCHAR, related_searches VARCHAR,
        search_normalized_url VARCHAR, search_terms LONGVARCHAR, alternative_title VARCHAR,
        page_language VARCHAR, password_state INTEGER DEFAULT 0 NOT NULL,
        has_url_keyed_image BOOLEAN NOT NULL);
    CREATE TABLE context_annotations(visit_id INTEGER PRIMARY KEY,
        context_annotation_flags INTEGER NOT NULL, duration_since_last_visit INTEGER,
        page_end_reason INTEGER, total_foreground_duration INTEGER,
        browser_type INTEGER DEFAULT 0 NOT NULL, window_id INTEGER DEFAULT -1 NOT NULL,
        tab_id INTEGER DEFAULT -1 NOT NULL, task_id INTEGER DEFAULT -1 NOT NULL,
        root_task_id INTEGER DEFAULT -1 NOT NULL, parent_task_id INTEGER DEFAULT -1 NOT NULL,
        response_code INTEGER DEFAULT 0 NOT NULL);
    CREATE TABLE clusters_and_visits(cluster_id INTEGER NOT NULL, visit_id INTEGER NOT NULL,
        score NUMERIC DEFAULT 0 NOT NULL, engagement_score NUMERIC DEFAULT 0 NOT NULL,
        url_for_deduping LONGVARCHAR NOT NULL, normalized_url LONGVARCHAR NOT NULL,
        url_for_display LONGVARCHAR NOT NULL, interaction_state INTEGER DEFAULT 0 NOT NULL,
        PRIMARY KEY(cluster_id,visit_id)) WITHOUT ROWID;
    CREATE TABLE visited_links(id INTEGER PRIMARY KEY AUTOINCREMENT, link_url_id INTEGER NOT NULL,
        top_level_url LONGVARCHAR NOT NULL, frame_url LONGVARCHAR NOT NULL,
        visit_count INTEGER DEFAULT 0 NOT NULL);
'''


def _history(cleaned):
    """A History database; `cleaned` leaves visits and urls empty, as a history clear does."""
    db = sqlite3.connect(':memory:')
    db.executescript(_SCHEMA)
    if not cleaned:
        db.execute("INSERT INTO urls VALUES (7, 'https://a.test/page', 'T', 1, 0, ?, 0)", (MICROS,))
        db.execute('INSERT INTO visits VALUES (1, 7, ?)', (MICROS + 2_000_000,))
    # Visit 1: every table; visit 2: a search with unset durations; visit 3: two clusters, no context.
    db.execute("INSERT INTO content_annotations (visit_id, annotation_flags, search_normalized_url, "
               "search_terms, alternative_title, password_state, has_url_keyed_image) "
               "VALUES (1, 0, '', '', 'Alt', 2, 0), "
               "(2, 0, 'https://search.test/?q=x', 'x', '', 0, 0)")
    db.execute('INSERT INTO context_annotations VALUES '
               '(1, 0, 5000000, 6, 1500000, 1, 77, 88, ?, ?, -1, 200), '
               '(2, 0, -1000000, 0, -1000000, 1, 77, 88, -1, -1, -1, 0)', (MICROS, MICROS))
    db.execute("INSERT INTO clusters_and_visits VALUES "
               "(4, 1, 0, 0, 'a.test/page', 'https://a.test/page', 'a.test/page', 0), "
               "(5, 3, 0, 0, 'b.test', 'https://b.test/', 'b.test', 1), "
               "(6, 3, 0, 0, 'b.test', 'https://b.test/', 'b.test', 2)")
    return db


class VisitAnnotationsTest(unittest.TestCase):
    def test_a_cleaned_history_keeps_its_annotated_visits(self):
        rows = read_visit_annotations(_history(cleaned=True))
        self.assertEqual([r[16] for r in rows], [1, 2, 3])
        first = rows[0]
        self.assertEqual(first[0], '')                     # no visits row, so no Visit Time
        self.assertEqual(first[1], WHEN)                   # Task ID Time
        self.assertEqual(first[2:4], ('https://a.test/page', 'clusters_and_visits.normalized_url'))
        self.assertEqual(first[5:7], ('Alt', 'kHasPasswordField (2)'))
        self.assertEqual(first[7:13], (1.5, 5.0, 'END_CLOSE (6)', 200, 88, 77))
        self.assertEqual(first[13:16], ('4', 'kDefault (0)', 'No'))

    def test_unset_values_are_blank(self):
        second = read_visit_annotations(_history(cleaned=True))[1]
        self.assertEqual(second[1], '')                    # task_id -1
        self.assertEqual(second[2:5], ('https://search.test/?q=x',
                                       'content_annotations.search_normalized_url', 'x'))
        self.assertEqual(second[7:9], ('', ''))            # -1 second durations
        self.assertEqual(second[9:11], ('END_NONE (0)', 0))

    def test_a_visit_in_two_clusters_lists_both(self):
        third = read_visit_annotations(_history(cleaned=True))[2]
        self.assertEqual(third[1], '')                     # no context_annotations row
        self.assertEqual(third[13:15], ('5, 6', 'kHidden (1), kDone (2)'))

    def test_repeated_states_stay_paired_with_their_clusters(self):
        db = _history(cleaned=True)
        db.execute("INSERT INTO clusters_and_visits VALUES (7, 3, 0, 0, 'b.test', 'https://b.test/', 'b.test', 1)")
        third = read_visit_annotations(db)[2]
        self.assertEqual(third[13:15], ('5, 6, 7', 'kHidden (1), kDone (2), kHidden (1)'))

    def test_visits_without_a_urls_table_keep_their_time(self):
        db = _history(cleaned=False)
        db.execute('DROP TABLE urls')
        first = read_visit_annotations(db)[0]
        self.assertEqual(first[0], WHEN + datetime.timedelta(seconds=2))
        self.assertEqual(first[2:4], ('https://a.test/page', 'clusters_and_visits.normalized_url'))

    def test_a_surviving_visit_takes_its_time_and_url(self):
        first = read_visit_annotations(_history(cleaned=False))[0]
        self.assertEqual(first[0], WHEN + datetime.timedelta(seconds=2))
        self.assertEqual(first[2:4], ('https://a.test/page', 'urls'))
        self.assertEqual(first[15], 'Yes')

    def test_a_database_without_the_tables_gives_none(self):
        db = sqlite3.connect(':memory:')
        self.assertIsNone(read_visit_annotations(db))


class OlderSchemaAndOddValuesTest(unittest.TestCase):
    def test_a_context_table_without_task_tab_window_or_response_columns(self):
        """The shape of hickman_a13's Edge History (meta version 55)."""
        db = sqlite3.connect(':memory:')
        db.executescript(
            'CREATE TABLE urls(id INTEGER PRIMARY KEY, url LONGVARCHAR);'
            'CREATE TABLE visits(id INTEGER PRIMARY KEY, url INTEGER NOT NULL, visit_time INTEGER NOT NULL);'
            'CREATE TABLE context_annotations(visit_id INTEGER PRIMARY KEY, '
            'context_annotation_flags INTEGER NOT NULL, duration_since_last_visit INTEGER, '
            'page_end_reason INTEGER, total_foreground_duration INTEGER);')
        db.execute("INSERT INTO urls VALUES (7, 'https://a.test/page')")
        db.execute('INSERT INTO visits VALUES (1, 7, ?)', (MICROS,))
        db.execute('INSERT INTO context_annotations VALUES (1, 0, -1000000, 4, 2500000)')
        (row,) = read_visit_annotations(db)
        self.assertEqual(row[0], WHEN)
        self.assertEqual(row[1], '')                       # no task_id column
        self.assertEqual(row[2:4], ('https://a.test/page', 'urls'))
        self.assertEqual(row[7:10], (2.5, '', 'END_NEW_NAVIGATION (4)'))
        self.assertEqual(row[10:13], ('', '', ''))         # no response_code, tab_id, window_id
        self.assertEqual(row[15:17], ('Yes', 1))

    def test_a_value_that_is_not_an_integer_is_kept_as_stored(self):
        db = _history(cleaned=True)
        db.execute("UPDATE context_annotations SET total_foreground_duration = 'x', tab_id = 'y' "
                   "WHERE visit_id = 1")
        first = read_visit_annotations(db)[0]
        self.assertEqual(first[7], 'x')
        self.assertEqual(first[11], 'y')

    def test_empty_annotation_tables_give_no_rows(self):
        db = sqlite3.connect(':memory:')
        db.executescript(_SCHEMA)
        self.assertEqual(read_visit_annotations(db), [])


if __name__ == '__main__':
    unittest.main()
