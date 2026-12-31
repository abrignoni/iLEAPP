"""Tests that LAVA manifest record_count matches rows written when insertion fails."""

import os
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts import ilapfuncs, lavafuncs
from scripts.context import Context

__artifacts_v2__ = {
    "first_batch_partial": {
        "name": "First Batch Partial",
        "category": "Test",
        "description": "Synthetic first batch failure",
        "output_types": ["lava"],
    },
    "first_batch_zero": {
        "name": "First Batch Zero",
        "category": "Test",
        "description": "Synthetic first row failure",
        "output_types": ["lava"],
    },
    "later_batch_partial": {
        "name": "Later Batch Partial",
        "category": "Test",
        "description": "Synthetic second batch failure",
        "output_types": ["lava"],
    },
    "recovery_error": {
        "name": "Recovery Error",
        "category": "Test",
        "description": "Synthetic recount failure during write error recovery",
        "output_types": ["lava"],
    },
}


class TestLavaRecordCountOnWriteError(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="ileapp_lava_count_")
        self.report_dir = os.path.join(self.tmpdir, "report")
        os.makedirs(self.report_dir, exist_ok=True)
        lavafuncs.initialize_lava(self.tmpdir, self.tmpdir, "fs")
        self.seeker = SimpleNamespace()

    def tearDown(self):
        if lavafuncs.lava_db is not None:
            try:
                lavafuncs.lava_db.close()
            except sqlite3.ProgrammingError:
                pass
            lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    @staticmethod
    def _manifest_entry(artifact_name):
        for entry in lavafuncs.lava_data["artifacts"].get("Test", []):
            if entry.get("name") == artifact_name:
                return entry
        raise AssertionError(f"Missing manifest entry for {artifact_name!r}")

    def _run_failing(self, fn, artifact_name, total_rows):
        with self.assertRaises(OverflowError):
            fn([], self.report_dir, self.seeker, False, "UTC")
        entry = self._manifest_entry(artifact_name)
        table_name = entry["tablename"]
        actual_rows = lavafuncs.lava_db.execute(
            f"SELECT COUNT(*) FROM {lavafuncs.quote_sql_name(table_name)}"
        ).fetchone()[0]
        self.assertEqual(entry["record_count"], actual_rows)
        self.assertLess(entry["record_count"], total_rows)
        return entry["record_count"]

    def test_first_batch_failure_updates_manifest_to_actual_rows(self):
        @ilapfuncs.artifact_processor
        def first_batch_partial(_files_found, _report_folder, _seeker, _wrap_text, _tz):
            rows = [(i, f"row-{i}") for i in range(5)]
            rows[2] = (2, 1 << 63)
            return ("ID", "Value"), rows, "synthetic.db"

        count = self._run_failing(first_batch_partial, "First Batch Partial", 5)
        self.assertEqual(count, 2)

    def test_first_row_failure_sets_manifest_count_to_zero(self):
        @ilapfuncs.artifact_processor
        def first_batch_zero(_files_found, _report_folder, _seeker, _wrap_text, _tz):
            rows = [(i, f"row-{i}") for i in range(4)]
            rows[0] = (0, 1 << 63)
            return ("ID", "Value"), rows, "synthetic.db"

        count = self._run_failing(first_batch_zero, "First Batch Zero", 4)
        self.assertEqual(count, 0)

    def test_later_batch_failure_updates_manifest_to_actual_rows(self):
        @ilapfuncs.artifact_processor
        def later_batch_partial(_files_found, _report_folder, _seeker, _wrap_text, _tz):
            rows = [(i, f"row-{i}") for i in range(10005)]
            rows[10002] = (10002, 1 << 63)
            return ("ID", "Value"), rows, "synthetic.db"

        count = self._run_failing(later_batch_partial, "Later Batch Partial", 10005)
        self.assertEqual(count, 10002)

    def test_count_recovery_error_preserves_original_write_failure(self):
        @ilapfuncs.artifact_processor
        def recovery_error(_files_found, _report_folder, _seeker, _wrap_text, _tz):
            rows = [(i, f"row-{i}") for i in range(3)]
            rows[1] = (1, 1 << 63)
            return ("ID", "Value"), rows, "synthetic.db"

        with (
            patch.object(
                ilapfuncs,
                "lava_table_row_count",
                side_effect=sqlite3.OperationalError("database closed"),
            ),
            patch.object(ilapfuncs, "logfunc") as mock_logfunc,
        ):
            with self.assertRaises(OverflowError):
                recovery_error([], self.report_dir, self.seeker, False, "UTC")

        logged = [str(call.args[0]) for call in mock_logfunc.call_args_list if call.args]
        self.assertTrue(
            any(
                "Failed to update LAVA record count" in msg and "database closed" in msg
                for msg in logged
            ),
            f"Expected recount error log, got: {logged!r}",
        )


if __name__ == "__main__":
    unittest.main()
