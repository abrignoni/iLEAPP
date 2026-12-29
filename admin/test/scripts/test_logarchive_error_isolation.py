"""Tests that a failing logarchive follow-up artifact does not stop the rest."""

import os
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import ileapp
from scripts import lavafuncs
from scripts.context import Context


class _FakeLoader:
    def __init__(self, plugins):
        self.plugins = list(plugins)
        self._by_name = {p.name: p for p in self.plugins}

    def __getitem__(self, name):
        return self._by_name[name]

    def __len__(self):
        return len(self.plugins)


def _spec(name, module_name, method, search=None, category="Logs"):
    return SimpleNamespace(
        name=name,
        module_name=module_name,
        category=category,
        search=search,
        artifact_info={},
        method=method,
    )


class TestLogarchiveErrorIsolation(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp(prefix="ileapp_logarchive_")
        self.in_dir = os.path.join(self.tmpdir, "in")
        self.out_dir = os.path.join(self.tmpdir, "out")
        self.data_dir = os.path.join(self.out_dir, "data")
        os.makedirs(self.in_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(os.path.join(self.out_dir, "_HTML", "_Script_Logs"), exist_ok=True)
        with open(os.path.join(self.in_dir, "trace.log"), "w", encoding="utf-8") as fh:
            fh.write("ok")
        lavafuncs.initialize_lava(self.out_dir, self.out_dir, "fs")
        self.out_params = SimpleNamespace(
            output_folder_base=self.out_dir,
            data_folder=self.data_dir,
        )
        self.logs = []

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

    def _run_with_plugins(
        self,
        logarchive_fn,
        artifacts_fn,
        extra_plugins,
        include_artifacts_plugin=True,
        following_plugins=(),
    ):
        last_build = _spec("last_build", "lastBuild", lambda *_a: None, search=None)
        crash_ver = _spec(
            ileapp.CRASH_REPORT_VERSION, "iosVersionDiagnosticReports", lambda *_a: None, search=None
        )
        logarchive = _spec("logarchive", "logarchive", logarchive_fn, search=["*/trace.log"])
        loader_plugins = [last_build, crash_ver, logarchive]
        if include_artifacts_plugin:
            loader_plugins.append(_spec("logarchive_artifacts", "logarchive", artifacts_fn))
        loader_plugins.extend(extra_plugins)
        loader_plugins.extend(following_plugins)
        loader = _FakeLoader(loader_plugins)
        with (
            patch.object(ileapp, "logfunc", side_effect=lambda msg="": self.logs.append(str(msg))),
            patch.object(ileapp, "write_device_info"),
            patch.object(ileapp, "write_lava_only_log"),
            patch.object(ileapp.report, "generate_report"),
        ):
            result = ileapp.crunch_artifacts(
                [logarchive, *following_plugins],
                "fs",
                self.in_dir,
                self.out_params,
                True,
                loader,
                {},
                "UTC",
                None,
            )
        self.assertTrue(result)

    @staticmethod
    def _create_table(_db_path, table_name):
        lavafuncs.lava_db.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (id INTEGER)")
        lavafuncs.lava_db.commit()

    def test_failing_derived_artifact_does_not_stop_next_or_mark_logarchive_error(self):
        ran = []

        def run_logarchive(*_a):
            self._create_table(os.path.join(self.out_dir, lavafuncs.lava_db_name), "logarchive")

        def run_artifacts(files_found, *_a):
            self._create_table(files_found[0], "logarchive_artifacts")
            ran.append("logarchive_artifacts")

        def run_first(*_a):
            ran.append("first_derived")
            raise RuntimeError("boom")

        def run_second(*_a):
            ran.append("second_derived")

        self._run_with_plugins(
            run_logarchive,
            run_artifacts,
            [
                _spec("first_derived", "logarchive", run_first),
                _spec("second_derived", "logarchive", run_second),
            ],
        )

        self.assertEqual(ran, ["logarchive_artifacts", "first_derived", "second_derived"])
        statuses = {
            (m.get("artifact_name"), m["module_status"])
            for m in lavafuncs.lava_data["modules"]
        }
        self.assertIn(("logarchive", "Complete"), statuses)
        self.assertNotIn(("logarchive", "Error"), statuses)
        self.assertIn(("first_derived", "Error"), statuses)
        joined = "\n".join(self.logs)
        self.assertIn("Reading first_derived artifact had errors!", joined)
        self.assertIn("Error was boom", joined)
        self.assertIn("Exception Traceback:", joined)

    def test_failing_logarchive_artifacts_skips_derived_and_keeps_logarchive_complete(self):
        ran = []

        def run_logarchive(*_a):
            self._create_table(os.path.join(self.out_dir, lavafuncs.lava_db_name), "logarchive")

        def run_artifacts(files_found, *_a):
            self._create_table(files_found[0], "logarchive_artifacts")
            raise RuntimeError("artifacts boom")

        def run_derived(*_a):
            ran.append("derived")

        def run_unrelated(*_a):
            ran.append("unrelated")

        self._run_with_plugins(
            run_logarchive,
            run_artifacts,
            [_spec("derived", "logarchive", run_derived)],
            following_plugins=[_spec("unrelated", "unrelatedMod", run_unrelated, search=["*/trace.log"])],
        )

        self.assertEqual(ran, ["unrelated"])
        statuses = {
            (m.get("artifact_name"), m["module_status"])
            for m in lavafuncs.lava_data["modules"]
        }
        self.assertIn(("logarchive", "Complete"), statuses)
        self.assertNotIn(("logarchive", "Error"), statuses)
        self.assertIn(("logarchive_artifacts", "Error"), statuses)
        self.assertIn(("unrelated", "Complete"), statuses)
        joined = "\n".join(self.logs)
        self.assertIn("Reading logarchive_artifacts artifact had errors!", joined)
        self.assertIn("Error was artifacts boom", joined)
        self.assertIn("Exception Traceback:", joined)

    def test_missing_logarchive_artifacts_plugin_does_not_abort_unrelated_plugins(self):
        ran = []

        def run_logarchive(*_a):
            self._create_table(os.path.join(self.out_dir, lavafuncs.lava_db_name), "logarchive")

        def run_unrelated(*_a):
            ran.append("unrelated")

        self._run_with_plugins(
            run_logarchive,
            lambda *_a: None,
            [],
            include_artifacts_plugin=False,
            following_plugins=[_spec("unrelated", "unrelatedMod", run_unrelated, search=["*/trace.log"])],
        )

        self.assertEqual(ran, ["unrelated"])
        statuses = {
            (m.get("artifact_name"), m["module_status"])
            for m in lavafuncs.lava_data["modules"]
        }
        self.assertIn(("logarchive", "Complete"), statuses)
        self.assertNotIn(("logarchive", "Error"), statuses)
        self.assertIn(("logarchive_artifacts", "Error"), statuses)
        self.assertIn(("unrelated", "Complete"), statuses)
        joined = "\n".join(self.logs)
        self.assertIn("Reading logarchive_artifacts artifact had errors!", joined)
        self.assertIn("Exception Traceback:", joined)


if __name__ == "__main__":
    unittest.main()
