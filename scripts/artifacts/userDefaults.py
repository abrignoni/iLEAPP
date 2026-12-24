__artifacts_v2__ = {
    "user_defaults": {
        "name": "Application User Defaults",
        "description": "Keys and values of the Library/Preferences plist named with the "
                       "application's bundle identifier followed by .plist, inside the data "
                       "container whose metadata plist names that identifier. Other preference "
                       "plists in the container and app group containers are not read.",
        "author": "@jfhyla, Claude",
        "creation_date": "2024-12-16",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": ("One row per top-level key. Item is a text form of the stored value and does not state "
                 "its original type, so the number 1 and the text 1 look the same. Nested dictionaries and"
                 " lists are shown whole in one cell. Binary data is shown as Python bytes text (b'...' or"
                 " b\"...\"), and inside a dictionary or list its backslashes are doubled. Plists or keyed "
                 "archives inside binary data are not decoded. Plist dates are shown in UTC, in ISO format"
                 " with no zone marker, and what a date marks is not established here. A binary plist date"
                 " before year 1 or after year 9999 is shown as date out of range, with the stored number "
                 "of seconds from 2001-01-01 UTC, to 15 significant digits. The log line saying such "
                 "values are reported empty comes from the shared plist reader and does not apply to this "
                 "artifact. The number -63114076800 is the value of Foundation's Date.distantPast "
                 "constant: "
                 "https://github.com/swiftlang/swift-foundation/blob/d113ddb6afeda3ca33ee8ad4a113ecd2b9c51371/Sources/FoundationEssentials/Date.swift#L161."
                 " Application Container ID is the name of the application's data container folder, not "
                 "the MCMMetadataUUID value in its metadata plist. About the store: "
                 "https://developer.apple.com/documentation/foundation/userdefaults"),
        "paths": (
            "*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist",
            "*/Containers/Data/Application/*/Library/Preferences/*.plist",
        ),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "adjustments-alt",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 4,742 rows",
            "hickman_ios13": "iOS 13.3.1 | 2,926 rows",
            "hickman_ios14": "iOS 14.3 | 2,555 rows",
            "jess_ios15": "iOS 15.0.2 | 693 rows",
            "hickman_ios15": "iOS 15.3.1 | 2,655 rows",
            "magnet_ios16": "iOS 16.1.1 | 1,471 rows",
            "belkactf6_tar": "iOS 16.3 | 411 rows",
            "abe_ios16": "iOS 16.5 | 3,654 rows",
            "felix23_ios16": "iOS 16.5 | 866 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1,573 rows",
            "fsfull002_ios17": "iOS 17.1 | 1,855 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 658 rows",
            "hc_ios17_2": "iOS 17.2.1 | 2,314 rows",
            "iphone11_ios17": "iOS 17.3 | 3,973 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 500 rows",
            "otto_ios17": "iOS 17.5.1 | 4,204 rows",
            "felix_ios17": "iOS 17.6.1 | 1,928 rows",
            "iphone14plus_ios18": "iOS 18.0 | 831 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1,178 rows",
            "dexter_ios18": "iOS 18.3.2 | 3,102 rows",
            "iphone12_ios18": "iOS 18.7 | 1,837 rows",
            "hc_ios18_7": "iOS 18.7.8 | 2,797 rows",
            "falken_ios26": "iOS 26.2.1 | 1,037 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1,421 rows",
            "hc_ios26": "iOS 26.5.2 | 3,121 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2,746 rows",
        },
    }
}

import datetime
import inspect
import pathlib
import plistlib
import struct

from scripts.ilapfuncs import artifact_processor, get_plist_file_content


def clean_data(obj):
    """Convert plist-only value types into report-friendly values."""
    if isinstance(obj, dict):
        return {key: clean_data(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return [clean_data(item) for item in obj]
    if isinstance(obj, datetime.datetime):
        return obj.isoformat()
    if isinstance(obj, bytes):
        return str(obj)
    return obj


def read_out_of_range_dates(file_path):
    """Return a binary plist's content with the seconds of each date datetime cannot hold.

    get_plist_file_content reads such a date as None. Returns None when the file is not a
    binary plist, holds no such date, or this Python has no private parser to read it with.
    """
    parser_class = getattr(plistlib, '_BinaryPlistParser', None)
    if parser_class is None:
        return None
    found = []

    class _Dates(parser_class):
        def _read_object(self, ref):
            try:
                return super()._read_object(ref)
            except OverflowError:
                self._fp.seek(self._object_offsets[ref] + 1)
                found.append(struct.unpack('>d', self._fp.read(8))[0])
                return f'date out of range: {found[-1]:.15g} seconds from 2001-01-01 UTC'

    # aware_datetime is a parameter from Python 3.13
    arguments = {'dict_type': dict}
    if 'aware_datetime' in inspect.signature(parser_class.__init__).parameters:
        arguments['aware_datetime'] = False
    with open(file_path, 'rb') as file:
        if file.read(8) != b'bplist00':
            return None
        content = _Dates(**arguments).parse(file)
    return content if found else None


@artifact_processor
def user_defaults(context):
    files_found = context.get_files_found()
    applications = {}
    source_dirs = set()
    data_headers = (
        "Application Bundle ID",
        "Application Container ID",
        "Key Name",
        "Item",
        "Source File",
    )

    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith("mobile_container_manager.metadata.plist"):
            continue

        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue

        bundle_id = plist.get("MCMMetadataIdentifier")
        if bundle_id:
            container_id = pathlib.Path(file_found).parent.name
            applications[container_id] = bundle_id

    results = context.create_artifact_result(
        headers=data_headers,
    )

    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith("mobile_container_manager.metadata.plist"):
            continue

        plist_path = pathlib.Path(file_found)
        for container_id, bundle_id in applications.items():
            # <container>/Library/Preferences/<bundle id>.plist, compared as whole
            # path components so another plist whose name only ends with the
            # bundle identifier is not read.
            if plist_path.name != f"{bundle_id}.plist":
                continue
            if plist_path.parent.parent.parent.name != container_id:
                continue

            plist = get_plist_file_content(file_found)
            if not isinstance(plist, dict):
                continue
            if plist:  # {} is also what an unreadable file gives
                plist = read_out_of_range_dates(file_found) or plist

            source_dirs.add(str(pathlib.Path(file_found).parent))
            source_file = context.get_relative_path(file_found)
            for key, item in plist.items():
                results.add_row((
                    bundle_id,
                    container_id,
                    key,
                    str(clean_data(item)),
                    source_file,
                ))

    results.set_source_path("\n".join(sorted(source_dirs)))
    return results
