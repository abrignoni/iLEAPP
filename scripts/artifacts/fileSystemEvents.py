__artifacts_v2__ = {
    "iosFileSystemEvents": {
        "name": "FSEvents",
        "description": "Path-level file-system event records from the fseventsd disk log stream",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "FSEvents records do not contain per-event timestamps. Event IDs are numbers, not "
            "times, and the references cited here do not say that a larger ID is a later "
            "event. Notifications can be coalesced, paths can be truncated, and a record does "
            "not establish which process or user caused an event. Interpret flags as "
            "file-system notifications and correlate them with other evidence. Covers the "
            "data volume stream at /private/var/.fseventsd, the stream at "
            "/private/var/mobile/.fseventsd, and the system volume stream at /.fseventsd, an "
            "iOS location listed in Nicole Ibrahim's SANS DFIR Summit 2017 FSEvents slides "
            "and read by mac_apt's iOS plugin. Any other folder named .fseventsd, such as the "
            "/DeveloperPatch/.fseventsd those slides also list, is matched as well but has "
            "not been seen in a test image. Extractions whose folders start at the data "
            "volume, such as filesystem2/, are matched too. Also covers "
            "/private/var/db/fseventsd, which held gzip pages on 8 of the 10 images in "
            "sample_data (278576 rows in all; ctf2020_ios12 and jess_ios15 had no such "
            "folder). On the seven of them that also had .fseventsd streams, no path from "
            "that folder also appears in those streams once the leading slash is ignored (on "
            "iphone11_ios17 and otto_ios17, also with a leading /private/var/ removed and "
            "compared with the data volume stream), so, by path, its rows add to them and do "
            "not repeat them. belkactf6_tar had no .fseventsd stream to compare. The macOS "
            "27.0.1 fseventsd binary carries the string /private/var/db/fseventsd; when "
            "fseventsd writes there and not to a volume's own .fseventsd is not established. "
            "The slides describe each record's path as relative; in the images checked, "
            "system volume paths start below /, data volume paths below /private/var and "
            "paths from /private/var/mobile/.fseventsd below /private/var/mobile, and a few "
            "system volume rows (67 of 222195 on ctf2020_ios12) begin with a slash. Rows from "
            "/private/var/db/fseventsd begin with a slash on all rows on seven images and on "
            "11324 of 38181 rows on belkactf6_tar; nearly all of those that begin with a "
            "slash start with /private/var (110204 of 110356 on iphone11_ios17). What a path "
            "from that folder with no leading slash is relative to is not established. The "
            "Source File column names the log file a row came from. Format Version is the "
            "first character of the page signature (1, 2 or 3). Record Extra is the 4-byte "
            "value after the node ID in a 3SLD record, shown as an unsigned number. Its "
            "meaning is not established (mac_apt names it Log_Unknown), and it is empty on "
            "1SLD and 2SLD rows. Supports gzip-wrapped 1SLD, 2SLD, and 3SLD streams; no 1SLD "
            "page was seen on the seven images checked for this. Format and flag research: "
            "Joachim Metz/libyal and Yogesh Khatri/mac_apt. References: "
            "https://github.com/libyal/dtformats/blob/4917c9bffc631503c9dbe77dddf14023a572bcef/documentation/MacOS%20File%20System%20Events%20Disk%20Log%20Stream%20format.asciidoc "
            "and "
            "https://github.com/ydkhatri/mac_apt/blob/6b1cd4e9301aab0da922d0a6b3f6900e945b7acb/plugins/fsevents.py "
            "and https://papers.put.as/papers/macosx/2017/summit_archive_1498158287.pdf "
            "(slides 7 and 10)"
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "file-search",
        "sample_data": {
            "abe_ios16": "1329852 rows (1319709 data volume, 10143 db/fseventsd)",
            "belkactf6_tar": "38181 rows (db/fseventsd)",
            "ctf2020_ios12": "3202200 rows (2980005 data volume, 222195 system volume)",
            "dexter_ios18": "1049469 rows (5881 db/fseventsd)",
            "felix_ios17": "5541502 rows (17896 db/fseventsd)",
            "hc_ios18_7": "iOS 18.7.8 | 27767 rows (11939 data volume, 15018 /private/var/mobile, 810 db/fseventsd)",
            "iphone11_ios17": "11901129 rows (6710489 data volume, 5080284 /private/var/mobile, 110356 db/fseventsd)",
            "iphone12_ios18": "1324929 rows (24494 db/fseventsd)",
            "jess_ios15": "16675 rows (no db/fseventsd folder)",
            "otto_ios17": "6722983 rows (4289753 data volume, 2362415 /private/var/mobile, 70815 db/fseventsd)",
        },
    },
    "iosFileSystemEventsCommunications": {
        "name": "FSEvents - Communications & Accounts",
        "description": "FSEvents records whose path contains one of a fixed list of text fragments "
                       "chosen for messaging, contacts, call history, mail and accounts paths (for "
                       "example /sms/, callhistory, addressbook, /accounts/, /mail/, facetime). A "
                       "path from any app that contains one of the fragments is included.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "This is a path-based subset of the FSEvents artifact. A matching path shows a "
            "file-system notification, not message content or proof of a user communication. "
            "A row can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "messages",
        "sample_data": {
            "abe_ios16": "2562 rows",
            "belkactf6_tar": "41 rows",
            "ctf2020_ios12": "4945 rows",
            "dexter_ios18": "2343 rows",
            "felix_ios17": "8874 rows",
            "fsfull002_ios17": "4629 rows",
            "hc_ios18_7": "212 rows",
            "hc_ios26": "26.5.2 | 2899 rows",
            "iphone11_ios17": "81869 rows",
            "iphone12_ios18": "11342 rows",
            "jess_ios15": "96 rows",
            "otto_ios17": "22151 rows",
        },
    },
    "iosFileSystemEventsUpdates": {
        "name": "FSEvents - Updates & Mobile Assets",
        "description": (
            "FSEvents records whose path contains one of: mobilesoftwareupdate, softwareupdate, "
            "mobile_installation, mobileinstallation, /installd/, installcoordination, "
            "mobileasset, launchservices, containermanagerd/staging."
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "This is a path-based subset. MobileAsset rows can represent many kinds of downloaded "
            "Apple assets and are not necessarily operating-system updates. Matching notifications "
            "do not, alone, prove completion or identify an actor. A row can also appear in the "
            "other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "device-mobile-up",
        "sample_data": {
            "abe_ios16": "47210 rows",
            "belkactf6_tar": "13522 rows",
            "ctf2020_ios12": "383208 rows",
            "dexter_ios18": "100529 rows",
            "felix_ios17": "538578 rows",
            "fsfull002_ios17": "338880 rows",
            "hc_ios18_7": "7534 rows",
            "hc_ios26": "26.5.2 | 278331 rows",
            "iphone11_ios17": "1270561 rows",
            "iphone12_ios18": "269976 rows",
            "jess_ios15": "142 rows",
            "otto_ios17": "618704 rows",
        },
    },
    "iosFileSystemEventsAppContainers": {
        "name": "FSEvents - App Containers",
        "description": "FSEvents records whose path contains containers/data/application/, "
                       "containers/bundle/application/ or containers/shared/appgroup/, in any "
                       "letter case.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "Container UUIDs should be mapped to bundle identifiers using container metadata. "
            "A container-path notification does not establish application execution or user "
            "interaction. Paths under Containers/Data/PluginKitPlugin, Containers/Data/System "
            "and Containers/Shared/SystemGroup hold none of the three fragments, so their "
            "rows are only in the FSEvents artifact and any other subset they match. A row "
            "can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "apps",
        "sample_data": {
            "abe_ios16": "202699 rows",
            "belkactf6_tar": "2171 rows",
            "ctf2020_ios12": "342796 rows",
            "dexter_ios18": "140534 rows",
            "felix_ios17": "287959 rows",
            "fsfull002_ios17": "44575 rows",
            "hc_ios18_7": "1506 rows",
            "hc_ios26": "26.5.2 | 29066 rows",
            "iphone11_ios17": "723791 rows",
            "iphone12_ios18": "170888 rows",
            "jess_ios15": "801 rows",
            "otto_ios17": "749177 rows",
        },
    },
    "iosFileSystemEventsLocation": {
        "name": "FSEvents - Location Services",
        "description": "FSEvents records whose path contains locationd, routined, geoservices, "
                       "corelocation or trackingavoidance, or has a component named maps, in any "
                       "letter case. A path from any app that matches is included.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "This is a path-based service-activity subset. It does not contain coordinates and "
            "does not establish the device's location. A row can also appear in the other "
            "FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "map-pin",
        "sample_data": {
            "abe_ios16": "377991 rows",
            "belkactf6_tar": "171 rows",
            "ctf2020_ios12": "132981 rows",
            "dexter_ios18": "38563 rows",
            "felix_ios17": "1871088 rows",
            "fsfull002_ios17": "309793 rows",
            "hc_ios18_7": "894 rows",
            "hc_ios26": "26.5.2 | 41873 rows",
            "iphone11_ios17": "3569462 rows",
            "iphone12_ios18": "43599 rows",
            "jess_ios15": "2601 rows",
            "otto_ios17": "1864222 rows",
        },
    },
    "iosFileSystemEventsSecurity": {
        "name": "FSEvents - Security",
        "description": "FSEvents records whose path contains one of: keychain, keybags, /lockdown, "
                       "passcode, /tcc/, trustd, protectedcloudstorage, in any letter case. A path "
                       "from any app that contains one of the fragments is included.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "This path-based subset does not expose credentials, prove authentication, or identify "
            "an actor. Interpret notifications with the underlying artifacts and system logs. "
            "A row can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield-lock",
        "sample_data": {
            "abe_ios16": "4238 rows",
            "belkactf6_tar": "88 rows",
            "ctf2020_ios12": "3374 rows",
            "dexter_ios18": "2121 rows",
            "felix_ios17": "14782 rows",
            "fsfull002_ios17": "7971 rows",
            "hc_ios18_7": "228 rows",
            "hc_ios26": "26.5.2 | 2294 rows",
            "iphone11_ios17": "22496 rows",
            "iphone12_ios18": "2680 rows",
            "jess_ios15": "322 rows",
            "otto_ios17": "21334 rows",
        },
    },
    "iosFileSystemEventsRestoreBackup": {
        "name": "FSEvents - Restore & Backup",
        "description": "FSEvents records whose path has a component named backup or backups, or "
                       "contains mobilebackup, backupd, .obliterated, erase_install, erase-install "
                       "or mobilesoftwareupdate/restore.log. A path from any app that matches is "
                       "included.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "This conservative path-based subset excludes generic 'no backup' preference names. "
            "A matching notification is not, by itself, proof that a restore, erase, or backup "
            "completed. A row can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "restore",
        "sample_data": {
            "abe_ios16": "8148 rows",
            "belkactf6_tar": "26 rows",
            "ctf2020_ios12": "13379 rows",
            "dexter_ios18": "1615 rows",
            "felix_ios17": "12864 rows",
            "fsfull002_ios17": "5679 rows",
            "hc_ios18_7": "83 rows",
            "hc_ios26": "26.5.2 | 1080 rows",
            "iphone11_ios17": "40444 rows",
            "iphone12_ios18": "2383 rows",
            "jess_ios15": "33 rows",
            "otto_ios17": "29426 rows",
        },
    },
    "iosFileSystemEventsWeb": {
        "name": "FSEvents - Web",
        "description": "FSEvents records whose path contains one of: safari, /webkit/, browserstate, "
                       "safaritabs, /cookies/, in any letter case. A path from any app that "
                       "contains one of the fragments is included, such as an app's own Cookies or "
                       "WebKit folder.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "This is a path-based subset and does not contain browsing content or prove a website "
            "visit. A row can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "world",
        "sample_data": {
            "abe_ios16": "2939 rows",
            "belkactf6_tar": "16 rows",
            "ctf2020_ios12": "29194 rows",
            "dexter_ios18": "6715 rows",
            "felix_ios17": "15038 rows",
            "fsfull002_ios17": "1591 rows",
            "hc_ios18_7": "23 rows",
            "hc_ios26": "26.5.2 | 2023 rows",
            "iphone11_ios17": "30295 rows",
            "iphone12_ios18": "10822 rows",
            "jess_ios15": "97 rows",
            "otto_ios17": "18529 rows",
        },
    },
    "iosFileSystemEventsPackageManagement": {
        "name": "FSEvents - APT & dpkg",
        "description": "FSEvents records whose path has a component named apt, dpkg, cydia, sileo "
                       "or zebra, or contains the text apt-, apt., dpkg- or dpkg. anywhere. The "
                       "text match also catches unrelated names that contain those letters, so "
                       "read each path before relating a row to a package manager.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "These paths can support investigation of nonstandard package-management activity. "
            "They are not labeled as proof of jailbreak status and should be correlated with "
            "other device evidence. On a system volume stream most rows can be the temporary "
            "*.dpkg-new names dpkg writes while unpacking a package (113335 of the 117767 "
            "system volume rows on ctf2020_ios12 end in .dpkg-new, and a further 1502 end in "
            ".dpkg-tmp). A row can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "package",
        "sample_data": {
            "belkactf6_tar": "1169 rows",
            "ctf2020_ios12": "119619 rows",
            "fsfull002_ios17": "1 row",
            "iphone11_ios17": "5 rows",
            "iphone12_ios18": "5 rows",
            "otto_ios17": "2 rows",
        },
    },
    "iosFileSystemEventsRemoved": {
        "name": "FSEvents - Removed Paths",
        "description": "FSEvents records carrying the Removed event flag",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-07-29",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "File System",
        "notes": (
            "The Removed flag is a file-system notification, not proof of intentional user "
            "deletion. Events can be coalesced and can carry Created and Removed together. "
            "A row can also appear in the other FSEvents subset artifacts."
        ),
        "paths": ("*/.fseventsd/*", "*/db/fseventsd/*"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "trash",
        "sample_data": {
            "abe_ios16": "378267 rows",
            "belkactf6_tar": "8796 rows",
            "ctf2020_ios12": "849929 rows",
            "dexter_ios18": "397791 rows",
            "felix_ios17": "1365569 rows",
            "fsfull002_ios17": "590924 rows",
            "hc_ios18_7": "8058 rows",
            "hc_ios26": "26.5.2 | 124508 rows",
            "iphone11_ios17": "3149145 rows",
            "iphone12_ios18": "313551 rows",
            "jess_ios15": "4227 rows",
            "otto_ios17": "1929418 rows",
        },
    },
}

import atexit
import glob
import os
import sqlite3
import struct
import tempfile
import time
import zlib

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_path, logfunc


_FLAGS = (
    (0x00000001, "Created"),
    (0x00000002, "Removed"),
    (0x00000004, "Inode metadata modified"),
    (0x00000008, "Renamed or moved"),
    (0x00000010, "Content modified"),
    (0x00000020, "Exchanged"),
    (0x00000040, "Finder information modified"),
    (0x00000080, "Directory created"),
    (0x00000100, "Permissions changed"),
    (0x00000200, "Extended attribute modified"),
    (0x00000400, "Extended attribute removed"),
    (0x00000800, "Document ID created"),
    (0x00001000, "Document revision"),
    (0x00002000, "Unmount pending"),
    (0x00004000, "Item cloned"),
    (0x00010000, "Clone notification"),
    (0x00020000, "Path truncated"),
    (0x00040000, "Remote directory event"),
    (0x00080000, "Last hard link removed"),
    (0x00100000, "Hard link"),
    (0x00400000, "Symbolic link"),
    (0x00800000, "File"),
    (0x01000000, "Directory"),
    (0x02000000, "Mount"),
    (0x04000000, "Unmount"),
    (0x20000000, "End of transaction"),
)
_KNOWN_FLAG_MASK = sum(value for value, _name in _FLAGS)
_RECORD_STRUCTS = {
    b"1SLD": struct.Struct("<QI"),
    b"2SLD": struct.Struct("<QIQ"),
    b"3SLD": struct.Struct("<QIQI"),
}
_COMMUNICATIONS = 1 << 0
_UPDATES = 1 << 1
_APP_CONTAINERS = 1 << 2
_LOCATION = 1 << 3
_SECURITY = 1 << 4
_RESTORE_BACKUP = 1 << 5
_WEB = 1 << 6
_PACKAGE_MANAGEMENT = 1 << 7
_REMOVED = 1 << 8
_REPORT_HEADERS = (
    "Event ID",
    "Path",
    "Event Flags",
    "Event Flags (Hex)",
    "Item Type",
    "Node ID",
    "Record Extra",
    "Format Version",
    "Source File",
)
_CACHE = {"key": None, "path": None}
_CACHE_PREFIX = "ileapp_fsevents_"

# How long a cache file must have gone untouched before another run treats it as abandoned.
# Generous on purpose: the cost of waiting is disk space, the cost of being wrong is making
# a concurrent run rebuild a cache that took minutes to write.
_STALE_CACHE_AGE_SECONDS = 24 * 60 * 60


def _path_has_component(path, names):
    components = set(path.replace("\\", "/").casefold().split("/"))
    return bool(components.intersection(names))


def _interest_mask(path, flags):
    normalized = path.replace("\\", "/").casefold()
    mask = 0

    if any(marker in normalized for marker in (
        "/sms/", "sms.db", "sms-temp.db", "imagent", "callhistory", "addressbook",
        "/accounts/", "accounts3", "/mail/", "mobilemail", "com.apple.messages",
        "activitymessagesapp", "icloud.apps.messages.business", "facetime",
    )):
        mask |= _COMMUNICATIONS

    if any(marker in normalized for marker in (
        "mobilesoftwareupdate", "softwareupdate", "mobile_installation",
        "mobileinstallation", "/installd/", "installcoordination", "mobileasset",
        "launchservices", "containermanagerd/staging",
    )):
        mask |= _UPDATES

    if any(marker in normalized for marker in (
        "containers/data/application/", "containers/bundle/application/",
        "containers/shared/appgroup/",
    )):
        mask |= _APP_CONTAINERS

    if any(marker in normalized for marker in (
        "locationd", "routined", "geoservices", "corelocation", "trackingavoidance",
    )) or _path_has_component(normalized, {"maps"}):
        mask |= _LOCATION

    if any(marker in normalized for marker in (
        "keychain", "keybags", "/lockdown", "passcode", "/tcc/", "trustd",
        "protectedcloudstorage",
    )):
        mask |= _SECURITY

    if (
        any(marker in normalized for marker in (
            "mobilesoftwareupdate/restore.log", "mobilebackup", "backupd",
            ".obliterated", "erase_install", "erase-install",
        ))
        or _path_has_component(normalized, {"backup", "backups"})
    ):
        mask |= _RESTORE_BACKUP

    if any(marker in normalized for marker in (
        "safari", "/webkit/", "browserstate", "safaritabs", "/cookies/",
    )):
        mask |= _WEB

    if _path_has_component(normalized, {"apt", "dpkg", "cydia", "sileo", "zebra"}) or any(
        marker in normalized for marker in ("dpkg-", "dpkg.", "apt-", "apt.")
    ):
        mask |= _PACKAGE_MANAGEMENT

    if flags & 0x00000002:
        mask |= _REMOVED

    return mask


def _remove_cache():
    if _CACHE["path"]:
        try:
            os.unlink(_CACHE["path"])
        except FileNotFoundError:
            pass
    _CACHE["key"] = None
    _CACHE["path"] = None


atexit.register(_remove_cache)


def _remove_stale_caches():
    """Delete cache files abandoned by a previous run that could not clean up after itself.

    atexit does not run when the interpreter is killed, so a run ended with SIGKILL or
    SIGTERM leaves its cache behind under a random mkstemp name that no later run can
    recognise. Observed on this machine as three orphans totalling 2.7 GB, the largest
    1.72 GB, from runs that were killed during a multi-corpus sweep.

    Only files untouched for _STALE_CACHE_AGE_SECONDS are removed, so a cache belonging to
    another iLEAPP running right now is never taken out from under it. Its own cache was
    written when its run started, which is far inside that window.
    """
    pattern = os.path.join(tempfile.gettempdir(), f"{_CACHE_PREFIX}*.sqlite")
    cutoff = time.time() - _STALE_CACHE_AGE_SECONDS
    for path in glob.glob(pattern):
        try:
            if os.path.getmtime(path) < cutoff:
                os.unlink(path)
        except OSError:
            # Gone already, or held open by a process that still wants it (Windows
            # refuses the unlink). Either way it is not this run's problem.
            continue


def _decode_flags(flags):
    names = [name for value, name in _FLAGS if flags & value]
    unknown = flags & ~_KNOWN_FLAG_MASK
    if unknown:
        names.append(f"Unknown flag bits 0x{unknown:08X}")
    return " | ".join(names) if names else "None"


def _item_type(flags):
    types = []
    for value, label in (
        (0x00800000, "File"),
        (0x01000000, "Directory"),
        (0x00400000, "Symbolic link"),
        (0x00100000, "Hard link"),
    ):
        if flags & value:
            types.append(label)
    return " | ".join(types)


def _decompress_members(compressed):
    remaining = compressed
    while remaining:
        decompressor = zlib.decompressobj(31)
        try:
            member = decompressor.decompress(remaining)
            member += decompressor.flush()
        except zlib.error:
            return
        if member:
            yield member
        if not decompressor.unused_data:
            return
        remaining = decompressor.unused_data


def _parse_stream(stream):
    offset = 0
    stream_length = len(stream)

    while offset + 12 <= stream_length:
        signature, _unknown, page_size = struct.unpack_from("<4sII", stream, offset)
        record_struct = _RECORD_STRUCTS.get(signature)
        if record_struct is None or page_size < 12:
            return

        page_end = offset + page_size
        if page_end > stream_length:
            return
        position = offset + 12

        while position < page_end:
            terminator = stream.find(b"\x00", position, page_end)
            if terminator < 0:
                break
            path = stream[position:terminator].decode("utf-8", errors="backslashreplace")
            position = terminator + 1
            if position + record_struct.size > page_end:
                break

            values = record_struct.unpack_from(stream, position)
            position += record_struct.size
            event_id, flags = values[:2]
            node_id = values[2] if len(values) >= 3 else None
            record_extra = values[3] if len(values) == 4 else None
            yield (
                event_id,
                path,
                _decode_flags(flags),
                f"0x{flags:08X}",
                _item_type(flags),
                node_id,
                record_extra,
                signature[:1].decode("ascii"),
                flags,
            )

        offset = page_end


def _cache_key(files_found):
    key = []
    for file_found in sorted(str(path) for path in files_found):
        try:
            stat_result = os.stat(file_found)
            key.append((file_found, stat_result.st_size, stat_result.st_mtime_ns))
        except OSError:
            key.append((file_found, None, None))
    return tuple(key)


def _cache_integer(value):
    if value is None or -(1 << 63) <= value < (1 << 63):
        return value
    return str(value)


def _build_cache(context):
    files_found = context.get_files_found()
    key = _cache_key(files_found)
    if key == _CACHE["key"] and _CACHE["path"] and os.path.exists(_CACHE["path"]):
        return _CACHE["path"]

    _remove_cache()
    _remove_stale_caches()
    descriptor, cache_path = tempfile.mkstemp(prefix=_CACHE_PREFIX, suffix=".sqlite")
    os.close(descriptor)

    # Register the path before the parse rather than after it. _remove_cache() deletes
    # whatever _CACHE["path"] holds, so for as long as this slot stays empty the only
    # reference to the file is the local variable above: any exit from here that is not a
    # successful build - an exception type the handler below does not catch, Ctrl-C,
    # sys.exit - would unwind to atexit with nothing recorded and leave the file behind.
    # The key stays None until the build succeeds, so the hit test above can never return a
    # half-written cache.
    _CACHE["path"] = cache_path

    database = sqlite3.connect(cache_path)
    try:
        database.execute("""
            CREATE TABLE events (
                event_id,
                path TEXT,
                event_flags TEXT,
                event_flags_hex TEXT,
                item_type TEXT,
                node_id,
                record_extra INTEGER,
                format_version TEXT,
                source_file TEXT,
                interest_mask INTEGER
            )
        """)
        insert_query = "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
        pending = []

        for file_found in files_found:
            file_found = str(file_found)
            relative_path = context.get_relative_path(file_found)
            try:
                with open(file_found, "rb") as event_file:
                    compressed = event_file.read()
            except OSError as ex:
                logfunc(f"Failed to read FSEvents file {relative_path}: {ex}")
                continue

            for member in _decompress_members(compressed):
                for row in _parse_stream(member):
                    event_id, path, flags_text, flags_hex, item_type, node_id, record_extra, \
                        format_version, raw_flags = row
                    pending.append((
                        _cache_integer(event_id),
                        path,
                        flags_text,
                        flags_hex,
                        item_type,
                        _cache_integer(node_id),
                        record_extra,
                        format_version,
                        relative_path,
                        _interest_mask(path, raw_flags),
                    ))
                    if len(pending) >= 10000:
                        database.executemany(insert_query, pending)
                        pending.clear()

        if pending:
            database.executemany(insert_query, pending)
        database.execute("CREATE INDEX events_interest_mask ON events(interest_mask)")
        database.commit()
    except (OSError, sqlite3.Error):
        database.close()
        _remove_cache()
        raise
    database.close()

    _CACHE["key"] = key
    return cache_path


def _report_rows(context, interest_mask=None):
    cache_path = _build_cache(context)
    query = """
        SELECT event_id, path, event_flags, event_flags_hex, item_type, node_id,
               record_extra, format_version, source_file
        FROM events
    """
    parameters = ()
    if interest_mask is not None:
        query += " WHERE (interest_mask & ?) != 0"
        parameters = (interest_mask,)
    query += " ORDER BY rowid"

    # The largest of these artifacts runs to millions of rows (3,569,449 on one registered
    # image, 2 GB held as a list), so rows stream into LAVA as the query yields them and the
    # source files are gathered in the same pass. The core replays the rows for the HTML
    # and TSV outputs; the HTML table is held back above the row limit as before.
    results = context.create_artifact_result(headers=_REPORT_HEADERS)
    sources = {}
    with sqlite3.connect(f"file:{get_sqlite_db_path(cache_path)}?mode=ro", uri=True) as database:
        for row in database.execute(query, parameters):
            results.add_row(row)
            sources.setdefault(row[-1])
    results.set_source_path("\n".join(sources))
    return results


@artifact_processor
def iosFileSystemEvents(context):
    return _report_rows(context)


@artifact_processor
def iosFileSystemEventsCommunications(context):
    return _report_rows(context, _COMMUNICATIONS)


@artifact_processor
def iosFileSystemEventsUpdates(context):
    return _report_rows(context, _UPDATES)


@artifact_processor
def iosFileSystemEventsAppContainers(context):
    return _report_rows(context, _APP_CONTAINERS)


@artifact_processor
def iosFileSystemEventsLocation(context):
    return _report_rows(context, _LOCATION)


@artifact_processor
def iosFileSystemEventsSecurity(context):
    return _report_rows(context, _SECURITY)


@artifact_processor
def iosFileSystemEventsRestoreBackup(context):
    return _report_rows(context, _RESTORE_BACKUP)


@artifact_processor
def iosFileSystemEventsWeb(context):
    return _report_rows(context, _WEB)


@artifact_processor
def iosFileSystemEventsPackageManagement(context):
    return _report_rows(context, _PACKAGE_MANAGEMENT)


@artifact_processor
def iosFileSystemEventsRemoved(context):
    return _report_rows(context, _REMOVED)
