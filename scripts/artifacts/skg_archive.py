__artifacts_v2__ = {
    "skg_archive": {
        "name": "SKG Archive",
        "description": "Parses the records in the skg_archive files under CoreSpotlight/SpotlightKnowledge. A record identical to one already read is reported once.",
        "author": "@JFHyla",
        "creation_date": "2024-12-03",
        "last_update_date": "2026-12-12",
        "version": "0.3",
        "date": "2025-04-11",
        "requirements": "mdplistlib",
        "category": "Device Activity",
        "notes": "Every matched skg_archive file is read: the skg_archive.V2 files in the "
                 "keyphrases and archives folders, and the skg_archive-<UUID> files in the "
                 "archives folders, seen only on the two iOS 18.0 images and only under "
                 "NSFileProtectionComplete. A record whose reported fields and Raw Data all "
                 "equal those of a record already read, from the same file or another, is "
                 "reported once, so the table does not show how many times or in which file a "
                 "record was stored. The run log gives the number of repeated records left "
                 "out. Column names are the attribute keys looked up in each record, and a "
                 "key a record does not hold is empty; kMDItemAuthorAddresses and "
                 "kMDItemRecipientAddresses were empty on every row of the five images in "
                 "sample_data, and no row from the iOS 18.0 images held a _kMDItemSnippet. "
                 "Raw Data is the whole decoded record as text. It also holds what no column "
                 "shows: the two leading values of each record (a string and a number, "
                 "meaning not established), _kMDItemExpirationDate, _kMDItemProtectionClass "
                 "and _kMDItemPersonaID, and, on some or all rows of the iOS 18.0 images, "
                 "kMDItemKeyphraseVersion and _kMDItemTextContentIndexExists. The six "
                 "kMDItemUserSharedReceived keys were found on 4 rows of "
                 "iphone14plus_ios18_mvs2025 and on no other image in sample_data. mdimport "
                 "-A on macOS 27.2.1 lists these six names with no display name and no "
                 "description, and what they record is not established here. The 4 rows are "
                 "com.apple.mobilemail records with no value in the other two date columns. "
                 "All 4 hold the same date, sender handle, recipient and transport. Each has "
                 "its own _kMDItemOID and _kMDItemExternalID, and their content types are "
                 "image types. Whether they record one received share or four is not "
                 "established. On those rows kMDItemUserSharedReceivedSender and "
                 "kMDItemUserSharedReceivedRecipientHandle hold empty text; both are kept as "
                 "columns so that a value stored there on another image is not shown only in "
                 "Raw Data. On those rows kMDItemUserSharedReceivedRecipient holds an "
                 "email-shaped value. On the 4 rows each of the six keys held a list of one "
                 "value. If a list holds more, the code shows the "
                 "first date in the date column and every value, separated by commas, in the "
                 "others. No image in sample_data has such a list, so this is not exercised. "
                 "Two rows can match in every other "
                 "column and differ only in Raw Data: on otto_ios17 there are 632 such pairs, "
                 "and in each pair one record holds _kMDItemExpirationDate and the other does "
                 "not, while every other value is equal. The three date columns "
                 "are decoded by the mdplist library, which reads each as a count of seconds "
                 "from 2001-01-01. LAVA stores them as UTC; no source for the time zone is "
                 "cited here.",
        "paths": (
            '*/CoreSpotlight/SpotlightKnowledge/index.V2/keyphrases/NSFileProtectionComplete/skg_archive.V2.*',
            '*/CoreSpotlight/SpotlightKnowledge/index.V2/archives/NSFileProtectionComplete/skg_archive.V2.*',
            '*/CoreSpotlight/SpotlightKnowledge/index.V2/archives/NSFileProtectionComplete/skg_archive-*',
            '*/CoreSpotlight/SpotlightKnowledge/index.V2/archives/NSFileProtectionCompleteUntilFirstUserAuthentication/skg_archive-*'
        ),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "otto_ios17": "iOS 17.5.1 | 2219 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 1396 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 26 rows",
            "iphone14plus_ios18": "iOS 18.0 | 62 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 21 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, logfunc
import mdplist
import nska_deserialize as nd
from collections import defaultdict
from pathlib import Path

def _values(stored):
    """The stored value as a list: empty when the key is absent, one item for a bare value."""
    if stored is None:
        return []
    return stored if isinstance(stored, (list, tuple)) else [stored]


def _first(stored):
    """First stored value, or None when there is none."""
    return next(iter(_values(stored)), None)


def _joined(stored):
    """Every stored value as text, or None when there is none."""
    return ', '.join(str(value) for value in _values(stored)) if _values(stored) else None


@artifact_processor
def skg_archive(context):

    data_list = []
    dedupe = 0
    grouped_files = defaultdict(list)

    for file_found in context.get_files_found():
        path = Path(file_found)
        grouped_files[path.parent].append(path.name)

        # deserialize_plist(path) opens the file and never closes it.
        with open(file_found, 'rb') as archive_file:
            sk_archive = nd.deserialize_plist_from_string(archive_file.read())
        for item in sk_archive:

            d = mdplist.loads(item['attributes']['container'])
            record  = (
                d[2].get('_kMDItemInterestingDate'),
                d[2].get('kMDItemContentCreationDate'),
                _first(d[2].get('kMDItemUserSharedReceivedDate')),
                d[2].get('_kMDItemBundleID'),
                d[2].get('_kMDItemOID'),
                d[2].get('_kMDItemExternalID'),
                d[2].get('_kMDItemDomainIdentifier'),
                d[2].get('_kMDItemSnippet'),
                d[2].get('kMDItemAuthorAddresses'),
                d[2].get('kMDItemAuthorEmailAddresses'),
                d[2].get('kMDItemAuthors'),
                d[2].get('kMDItemContentType'),
                d[2].get('kMDItemRecipientAddresses'),
                d[2].get('kMDItemRecipientEmailAddresses'),
                d[2].get('kMDItemRecipients'),
                _joined(d[2].get('kMDItemUserSharedReceivedSender')),
                _joined(d[2].get('kMDItemUserSharedReceivedSenderHandle')),
                _joined(d[2].get('kMDItemUserSharedReceivedRecipient')),
                _joined(d[2].get('kMDItemUserSharedReceivedRecipientHandle')),
                _joined(d[2].get('kMDItemUserSharedReceivedTransport')),
                str(d)
            )

            if record not in data_list:
                data_list.append(record)
            else:
                dedupe += 1

    #Build list of report files:
    result_parts = []
    for parent, filenames in grouped_files.items():
        result_parts.extend(f"{parent}/{filename}" for filename in filenames)

    report_files =  "\n".join(result_parts)

    logfunc(f'{dedupe} SKG Archive records deduplicated')

    data_headers = (
         ('_kMDItemInterestingDate', 'datetime'), ('kMDItemContentCreationDate', 'datetime'), ('kMDItemUserSharedReceivedDate', 'datetime'), '_kMDItemBundleID', '_kMDItemOID', '_kMDItemExternalID', '_kMDItemDomainIdentifier',
         '_kMDItemSnippet', 'kMDItemAuthorAddresses', 'kMDItemAuthorEmailAddresses', 'kMDItemAuthors', 'kMDItemContentType', 'kMDItemRecipientAddresses', 'kMDItemRecipientEmailAddresses', 'kMDItemRecipients',
         'kMDItemUserSharedReceivedSender', 'kMDItemUserSharedReceivedSenderHandle', 'kMDItemUserSharedReceivedRecipient', 'kMDItemUserSharedReceivedRecipientHandle', 'kMDItemUserSharedReceivedTransport', 'Raw Data')
    return data_headers, data_list, report_files

