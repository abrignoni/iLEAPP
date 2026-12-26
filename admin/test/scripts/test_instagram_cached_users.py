"""Tests for Instagram and Threads cached user plists using synthetic archives."""

import pathlib
import plistlib
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import instagramCachedUsers  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position


def _archive_ranking_plist(pk, username, full_name):
    """Build a minimal NSKeyedArchiver binary plist mimicking ranking entities."""
    objects = [
        "$null",
        {
            "$class": plistlib.UID(9),
            "NSDictionary<NSString *, IGGenericCacheableRankingEntity *>*entityIdsToEntities": (
                plistlib.UID(2)
            ),
        },
        {
            "$class": plistlib.UID(10),
            "NS.keys": [plistlib.UID(3)],
            "NS.objects": [plistlib.UID(4)],
        },
        pk,
        {
            "$class": plistlib.UID(11),
            "IGUser*user": plistlib.UID(5),
        },
        {
            "$class": plistlib.UID(12),
            "pk": plistlib.UID(3),
            "userName": plistlib.UID(6),
            "fullName": plistlib.UID(7),
        },
        username,
        full_name,
        {"$classname": "NSObject", "$classes": ["NSObject"]},
        {"$classname": "IGGenericCacheableRankingData", "$classes": ["IGGenericCacheableRankingData", "NSObject"]},
        {"$classname": "NSDictionary", "$classes": ["NSDictionary", "NSObject"]},
        {"$classname": "IGGenericCacheableRankingEntity", "$classes": ["IGGenericCacheableRankingEntity", "NSObject"]},
        {"$classname": "IGUser", "$classes": ["IGUser", "NSObject"]},
    ]
    return plistlib.dumps(
        {
            "$version": 100000,
            "$archiver": "NSKeyedArchiver",
            "$top": {"root": plistlib.UID(1)},
            "$objects": objects,
        },
        fmt=plistlib.PlistFormat.FMT_BINARY,
    )


def _archive_bootstrap_plist(pk, username, full_name):
    """Build a minimal NSKeyedArchiver binary plist mimicking shared_bootstraps."""
    objects = [
        "$null",
        {
            "$class": plistlib.UID(7),
            "users": plistlib.UID(2),
        },
        {
            "$class": plistlib.UID(8),
            "NS.objects": [plistlib.UID(3)],
        },
        {
            "$class": plistlib.UID(9),
            "pk": plistlib.UID(4),
            "userName": plistlib.UID(5),
            "fullName": plistlib.UID(6),
        },
        pk,
        username,
        full_name,
        {"$classname": "IGUserBootstrap", "$classes": ["IGUserBootstrap", "NSObject"]},
        {"$classname": "NSArray", "$classes": ["NSArray", "NSObject"]},
        {"$classname": "IGUser", "$classes": ["IGUser", "NSObject"]},
    ]
    return plistlib.dumps(
        {
            "$version": 100000,
            "$archiver": "NSKeyedArchiver",
            "$top": {"root": plistlib.UID(1)},
            "$objects": objects,
        },
        fmt=plistlib.PlistFormat.FMT_BINARY,
    )


class InstagramCachedUsersTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        tmp = pathlib.Path(self.tmpdir)
        files = []

        ig_container = (
            tmp / "private" / "var" / "mobile" / "Containers" / "Data" / "Application"
            / "11111111-1111-1111-1111-111111111111"
        )
        ig_meta = ig_container / ".com.apple.mobile_container_manager.metadata.plist"
        ig_meta.parent.mkdir(parents=True)
        ig_meta.write_bytes(
            plistlib.dumps({"MCMMetadataIdentifier": "com.burbn.instagram"}, fmt=plistlib.PlistFormat.FMT_BINARY)
        )
        files.append(str(ig_meta))

        ranking_plist = (
            ig_container / "Library" / "Caches" / "1001" / "ig-ranking-data"
            / "ig-ranking-data-ig-ranking-entity-ids-to-entities-and-additional-user-info.plist"
        )
        ranking_plist.parent.mkdir(parents=True)
        ranking_plist.write_bytes(_archive_ranking_plist("42", "alice", "Alice Example"))
        files.append(str(ranking_plist))

        threads_group = (
            tmp / "private" / "var" / "mobile" / "Containers" / "Shared" / "AppGroup"
            / "22222222-2222-2222-2222-222222222222"
        )
        threads_meta = threads_group / ".com.apple.mobile_container_manager.metadata.plist"
        threads_meta.parent.mkdir(parents=True)
        threads_meta.write_bytes(
            plistlib.dumps({"MCMMetadataIdentifier": "group.com.burbn.barcelona"}, fmt=plistlib.PlistFormat.FMT_BINARY)
        )
        files.append(str(threads_meta))

        threads_bootstrap = threads_group / "2002" / "user_bootstrap" / "shared_bootstraps.plist"
        threads_bootstrap.parent.mkdir(parents=True)
        threads_bootstrap.write_bytes(_archive_bootstrap_plist("84", "bob", "Bob Example"))
        files.append(str(threads_bootstrap))

        itunes_bootstrap = (
            tmp / "private" / "var" / "mobile" / "Containers" / "Shared" / "AppGroup"
            / "group.com.burbn.instagram" / "3003" / "user_bootstrap" / "shared_bootstraps.plist"
        )
        itunes_bootstrap.parent.mkdir(parents=True)
        itunes_bootstrap.write_bytes(_archive_bootstrap_plist("99", "carol", ""))
        files.append(str(itunes_bootstrap))

        barcelona_bootstrap = (
            tmp / "private" / "var" / "mobile" / "Containers" / "Shared" / "AppGroup"
            / "group.com.burbn.instagram" / "barcelona" / "3003" / "user_bootstrap"
            / "shared_bootstraps.plist"
        )
        barcelona_bootstrap.parent.mkdir(parents=True)
        barcelona_bootstrap.write_bytes(_archive_bootstrap_plist("99", "carol", ""))
        files.append(str(barcelona_bootstrap))

        Context.clear()
        Context.set_data_folder(str(tmp))
        Context.set_files_found(files)
        Context.set_module_name("instagramCachedUsers")
        Context.set_artifact_name("Instagram - Cached Users")

    def tearDown(self):
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_parses_ranking_bootstrap_and_app_identifiers(self):
        headers, rows, source_path = instagramCachedUsers.instagram_cached_users.__wrapped__(Context)

        self.assertEqual(
            headers,
            ("User ID", "Username", "Full Name", "Folder ID", "App (bundle ID)", "Source Type"),
        )
        self.assertEqual(
            set(rows),
            {
                ("42", "alice", "Alice Example", "1001", "com.burbn.instagram", "Ranking Cache"),
                ("84", "bob", "Bob Example", "2002", "group.com.burbn.barcelona", "Shared Bootstrap"),
                ("99", "carol", "", "3003", "group.com.burbn.instagram", "Shared Bootstrap"),
                (
                    "99",
                    "carol",
                    "",
                    "3003",
                    "group.com.burbn.instagram",
                    "Shared Bootstrap (Threads, barcelona)",
                ),
            },
        )
        self.assertNotIn(".com.apple.mobile_container_manager.metadata.plist", source_path)
        self.assertEqual(len(source_path.splitlines()), 4)


if __name__ == "__main__":
    unittest.main()
