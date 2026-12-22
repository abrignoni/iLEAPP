"""Predicate labels sit beside their own codes, and never cost the entity rows."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import biomeIntelligenceEntity as module  # noqa: E402

ENTITY = 'IntelligencePlatform.Entity.sqlite3'
ROWS = [(1, 'PS1', 0, '', 'plain'), (2, 'PS2', 7, 'PS3', 'related'), (3, 'PS9', 8, 'PS9', 'unknown')]


class EntityLabels(unittest.TestCase):

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        self.build(ENTITY, 'EntityCentricSubgraph(subject, predicate, relationshipId, '
                           'relationshipPredicate, object)', ROWS)

    def build(self, name, table, rows):
        db = sqlite3.connect(self.folder / name)
        db.execute(f'CREATE TABLE {table}')
        marks = ', '.join('?' * len(rows[0]))
        db.executemany(f'INSERT INTO {table.split("(")[0]} VALUES ({marks})', rows)
        db.commit()
        db.close()

    def run_artifact(self):
        context = mock.Mock()
        context.get_files_found.return_value = [str(path) for path in self.folder.iterdir()]
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = module.biomeIntelligenceEntities.__wrapped__(context)
        return headers, rows, ' '.join(str(call.args[0]) for call in log.call_args_list)

    def test_labels_sit_beside_their_codes(self):
        self.build('ontology.db', 'predicate(id, label)',
                   [('PS1', 'one'), ('PS2', 'two'), ('PS3', 'three')])
        headers, rows, _ = self.run_artifact()
        self.assertEqual(len(headers), 7)
        self.assertEqual(rows, [('1', 'PS1', 'one', 0, '', '', 'plain'),
                                ('2', 'PS2', 'two', 7, 'PS3', 'three', 'related'),
                                ('3', 'PS9', '', 8, 'PS9', '', 'unknown')])

    def test_rows_are_reported_without_labels(self):
        blank = [(str(s), p, '', r, q, '', o) for s, p, r, q, o in ROWS]
        _, rows, log = self.run_artifact()
        self.assertEqual(rows, blank)
        self.assertIn('no predicate labels', log)

        # Enough rows for many pages, then every page after the schema is overwritten.
        path = self.folder / 'ontology.db'
        self.build('ontology.db', 'predicate(id, label)',
                   [(f'PS{n}', 'x' * 200) for n in range(500)])
        data = bytearray(path.read_bytes())
        data[4096 * 3:] = b'\xff' * (len(data) - 4096 * 3)
        path.write_bytes(data)
        _, rows, log = self.run_artifact()
        self.assertEqual(rows, blank)
        self.assertIn('could not be read', log)


if __name__ == '__main__':
    unittest.main()
