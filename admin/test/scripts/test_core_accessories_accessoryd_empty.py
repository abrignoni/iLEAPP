"""Core Accessories on synthetic stores: an empty all_events table gives no rows and no error in
the AccessoryD and User Event artifacts, and AccessoryD records whose plists hold different keys share one set of columns.
"""
import os
import plistlib
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts.coreAccessoriesAcc import (  # pylint: disable=wrong-import-position
    get_coreAccessories)
from scripts.artifacts.coreAccessoriesUserEvent import (  # pylint: disable=wrong-import-position
    get_coreAccessoriesUserEvent)


class CoreAccessoriesAccessorydTest(unittest.TestCase):
    def run_artifact(self, events, artifact=get_coreAccessories, name='acc_analytics_accessoryd_v3.db'):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, name)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE all_events (id INTEGER PRIMARY KEY AUTOINCREMENT, '
                       'timestamp REAL, data BLOB)')
            db.executemany('INSERT INTO all_events (timestamp, data) VALUES (0, ?)',
                           [(plistlib.dumps(event, fmt=plistlib.PlistFormat.FMT_BINARY),) for event in events])
            db.commit()
            db.close()
            headers, rows, source = artifact.__wrapped__(  # pylint: disable=no-member
                SimpleNamespace(get_files_found=lambda: [path]))
            self.assertEqual(source, path)
        return headers, rows

    def test_empty_table(self):
        self.assertEqual(self.run_artifact([]), ([('eventTime', 'datetime')], []))
        self.assertEqual(self.run_artifact([], get_coreAccessoriesUserEvent, 'acc_analytics_UserEventAgent_v3.db'),
                         ([('eventTime', 'datetime')], []))

    def test_records_with_different_keys(self):
        headers, rows = self.run_artifact([
            {'eventTime': 1600000000000.0, 'accessoryName': 'Synthetic'},
            {'eventTime': 1600000001000.0, 'internalModuleType': 'Module'}])
        self.assertEqual(headers,
                         [('eventTime', 'datetime'), 'accessoryName', 'internalModuleType'])
        self.assertEqual(rows, [
            [datetime(2020, 9, 13, 12, 26, 40, tzinfo=timezone.utc), 'Synthetic', None],
            [datetime(2020, 9, 13, 12, 26, 41, tzinfo=timezone.utc), None, 'Module']])


if __name__ == '__main__':
    unittest.main()
