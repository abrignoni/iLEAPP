"""DuetExpertCenter Notifications reads nextAppLaunchTimestamp where the database has it.

The images older than iOS 18.7.8 have no such column. Every other value must still land under its own header,
with the launch time blank.
"""
import datetime
import os
import sqlite3
import tempfile
import unittest

from scripts.artifacts import duetNotificationSuggestions
from scripts.context import Context

# Stored column -> (stored value, header, reported value). Each value is different, so one
# reported under another header fails the test.
EPOCH = datetime.datetime(2001, 1, 1, tzinfo=datetime.timezone.utc)
COLUMNS = {
    'receiveTimestamp': (700000000, 'Received Timestamp', EPOCH + datetime.timedelta(seconds=700000000)),
    'latestOutcomeTimestamp': (700000100, 'Latest Outcome Timestamp',
                               EPOCH + datetime.timedelta(seconds=700000100)),
    'nextAppLaunchTimestamp': (700000200, 'Next App Launch Timestamp',
                               EPOCH + datetime.timedelta(seconds=700000200)),
    'bundleId': ('com.example.app', 'Bundle ID', 'com.example.app'),
    'isMessage': (11, 'Is Message', 11),
    'isGroupMessage': (12, 'Is Group Message', 12),
    'urgency': (13, 'Urgency', 13),
    'deliveryMethod': (14, 'Delivery Method', 14),
    'deliveryReason': (15, 'Delivery Reason', 15),
    'latestOutcome': (16, 'Latest Outcome', 16),
    'isProminent': (17, 'Is Prominent', 17),
    'isActive': (18, 'Is Active', 18),
    'numExpansions': (19, 'Expansions', 19),
    'notificationBodyLength': (20, 'Notification Body Length', 20),
    'threadId': ('thread', 'Thread ID', 'thread'),
    'contactId': ('contact', 'Contact ID', 'contact'),
    'receivedMode': ('mode', 'Received Mode', 'mode'),
    'rawIdentifier': ('raw', 'Raw Identifier', 'raw'),
    'uuid': ('uuid', 'UUID', 'uuid'),
}


class DuetNextAppLaunchTest(unittest.TestCase):

    def tearDown(self):
        Context.clear()

    def report(self, stored):
        """The one reported row, keyed by header name, for a table with these columns."""
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'notificationAndSuggestionDB.db')
            db = sqlite3.connect(path)
            db.execute(f"CREATE TABLE notifications ({', '.join(stored)})")
            db.execute(f"INSERT INTO notifications VALUES ({', '.join('?' * len(stored))})",
                       [value for value, _, _ in stored.values()])
            db.commit()
            db.close()
            Context.clear()
            Context.set_data_folder(folder)
            Context.set_files_found([path])
            headers, rows, _ = duetNotificationSuggestions.duetNotifications.__wrapped__(Context)
        row, = rows
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(len(row), len(names))
        return dict(zip(names, row))

    def test_each_value_is_under_its_own_header(self):
        self.assertEqual(self.report(COLUMNS),
                         {header: value for _, header, value in COLUMNS.values()})

    def test_a_database_without_the_column_gives_a_blank_launch_time(self):
        older = {name: entry for name, entry in COLUMNS.items() if name != 'nextAppLaunchTimestamp'}
        expected = {header: value for _, header, value in older.values()}

        self.assertEqual(self.report(older), {**expected, 'Next App Launch Timestamp': ''})


if __name__ == '__main__':
    unittest.main()
