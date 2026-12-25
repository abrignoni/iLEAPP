"""locServicesConfigClients reads the Routine.bundle entries under either key form (SYNTHETIC plists)."""
import plistlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import locServicesconfig

OLD_KEY = 'com.apple.locationd.bundle-/System/Library/LocationBundles/Routine.bundle'
NEW_KEY = 'p/System/Library/LocationBundles/Routine.bundle:'
ENTRY = {'FenceTimeStarted': 794059200.0, 'ReceivingLocationInformationTimeStopped': 794059260.0,
         'BundlePath': '/System/Library/LocationBundles/Routine.bundle'}


def run(plist):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'clients.plist'
        path.write_bytes(plistlib.dumps(plist))
        context = SimpleNamespace(get_files_found=lambda: [str(path)], get_relative_path=lambda value: Path(value).name)
        return locServicesconfig.locServicesConfigClients.__wrapped__(context)[1]


class ClientsTest(unittest.TestCase):
    def test_both_key_forms_give_the_five_rows(self):
        for key in (OLD_KEY, NEW_KEY):
            with self.subTest(key=key):
                rows = run({key: dict(ENTRY), 'p/System/Library/LocationBundles/Other.bundle:': {}})
                self.assertEqual([r[1] for r in rows], [
                    'FenceTimeStarted', 'ConsumptionPeriodBegin', 'ReceivingLocationInformationTimeStopped',
                    'Authorization', 'LocationTimeStopped'])
                self.assertEqual(rows[0][0], '2026-03-01 12:00:00')
                self.assertEqual(rows[1][0], '')
                self.assertEqual({r[2] for r in rows}, {key})

    def test_the_entry_of_another_bundle_gives_nothing(self):
        self.assertEqual(run({'p/System/Library/LocationBundles/Other.bundle:': dict(ENTRY)}), [])
        self.assertEqual(run({}), [])

    def test_the_further_entries_follow_with_the_keys_they_hold(self):
        repeated, milod = NEW_KEY + NEW_KEY[:-1], NEW_KEY + 'p/System/Library/LocationBundles/Milod.bundle'
        rows = run({milod: {'LocationTimeStopped': 794059200.0, 'BundlePath': 'synthetic'}, NEW_KEY: {},
                    repeated: dict(ENTRY), NEW_KEY + 'p/System/Library/LocationBundles/None.bundle': {}})
        self.assertEqual([r[2] for r in rows[:5]], [NEW_KEY] * 5)
        self.assertEqual([r[0] for r in rows[:5]], [''] * 5)
        self.assertCountEqual(rows[5:], [
            ('2026-03-01 12:00:00', 'LocationTimeStopped', milod),
            ('2026-03-01 12:00:00', 'FenceTimeStarted', repeated),
            ('2026-03-01 12:01:00', 'ReceivingLocationInformationTimeStopped', repeated)])

    def test_further_entries_without_the_reported_entry(self):
        entry = NEW_KEY + 'p/System/Library/LocationBundles/Milod.bundle'
        self.assertEqual(run({entry: {'Authorization': 4}}), [(4, 'Authorization', entry)])


if __name__ == '__main__':
    unittest.main()
