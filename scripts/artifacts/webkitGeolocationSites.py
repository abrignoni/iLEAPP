"""WebKit per-site geolocation prompt history (GeolocationSites.plist and GeolocationSitesV2.plist)."""

__artifacts_v2__ = {
    'webkit_geolocation_sites': {
        'name': 'WebKit - Geolocation Sites',
        'description': 'Site keys recorded when a web view location request was allowed or denied, '
                       'with the ChallengeCount and ChallengeDate stored for each key in '
                       'Library/WebKit/GeolocationSites.plist or GeolocationSitesV2.plist.',
        'author': '@AlexisBrignoni, Claude', 'creation_date': '2026-11-30',
        'last_update_date': '2026-11-30', 'requirements': 'none', 'category': 'Browsers',
        'notes': 'GeolocationSitesV2.plist is written by open-source WebKit '
                 '(WKWebGeolocationPolicyDeciderIOS.mm at commit ce5f083a). At that commit each key '
                 'is the host of the top-level origin, or the path when the requesting URL is a '
                 'file URL (https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L86-L91, https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKGeolocationProviderIOS.mm#L214); before '
                 'WebKit commit 3b4fe5b10cbb62c8be81aaf67b0c86a40dfbaccf the host was taken from the '
                 'web view\'s current URL. Which WebKit build wrote a given file is not established. '
                 'The path form was not seen in the 11 sample_data images. ChallengeCount moves by '
                 '+1 for each allow and -1 for each deny (https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L217, https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L310-L320); since WebKit commit '
                 '4429746eddd45f836344ec39a914d40d25b6c728 this includes decisions made without a '
                 'prompt, and in the first version only a prompt answer changed the count. While the '
                 'count is less than 24 hours old, 2 or more is allowed and -2 or less is denied '
                 'without a prompt (https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L53-L54, https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L168-L176). ChallengeDate is set each time the count is written. A count '
                 'older than 24 hours is read as 0 (https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L298-L308), so a stored count alone does not show a '
                 'permission in force at acquisition, and a count of 1 does not show a single '
                 'answer. The cited file has no code that removes a single entry; it deletes the '
                 'whole file when locationd posts its app reset notification (https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L57, https://github.com/WebKit/WebKit/blob/ce5f083afc40ba2454b6fca5baa4ba3e1fbc6ccb/Source/WebKit/UIProcess/ios/WKWebGeolocationPolicyDeciderIOS.mm#L226-L233). The code that writes '
                 'GeolocationSites.plist was not found in the cited WebKit sources. The message of '
                 'WebKit commit bbb71e0a35315e1d6b3df324925377bf7b55a789 (2023-02-01) says the new '
                 'logic was identical to the one WebKitLegacy used, except that the key is the host '
                 'instead of the full security origin; that statement is about the code on that '
                 'date. In the 11 sample_data images every GeolocationSites.plist key had the form '
                 'scheme://host and every GeolocationSitesV2.plist key was a bare host. Whether a '
                 'decision made without a prompt rewrites ChallengeDate in GeolocationSites.plist '
                 'is not established. Site and Challenge Count are reported as stored. Challenge '
                 'Date is a plist date in UTC; a numeric value is read as seconds since 2001-01-01 '
                 'UTC, a form handled here but not seen in the 11 sample_data images. Identifier is '
                 'the MCMMetadataIdentifier of the data container. Application is the name or names '
                 '(CFBundleDisplayName, CFBundleName or itemName) from Info.plist and '
                 'iTunesMetadata.plist files under Containers/Bundle that carry the same identifier; '
                 'different names are joined with a semicolon. It is blank when no such file under '
                 'Containers/Bundle carries the identifier, as for Safari on 7 of the 10 sample_data '
                 'images with a Safari row. In the 11 sample_data images GeolocationSites.plist was '
                 'found in the Safari and Chrome containers and GeolocationSitesV2.plist only in the '
                 'Chrome container.',
        'paths': (
            '*/Library/WebKit/GeolocationSites.plist',
            '*/Library/WebKit/GeolocationSitesV2.plist',
            '*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/[Cc]ontainers/Bundle/Application/*/*.app/Info.plist',
            '*/[Cc]ontainers/Bundle/Application/*/iTunesMetadata.plist',
        ),
        'output_types': 'standard', 'artifact_icon': 'map-pin',
        'sample_data': {
            'abe_ios16': 'iOS 16.5 | 2 rows',
            'cookbook_ios1751': 'iOS 17.5.1 | 2 rows',
            'ctf2020_ios12': 'iOS 12.4 | 1 row',
            'dexter_ios18': 'iOS 18.3.2 | 4 rows',
            'felix_ios17': 'iOS 17.6.1 | 1 row',
            'hc_ios17_2': 'iOS 17.2.1 | 1 row',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 1 row',
            'jess_ios15': 'iOS 15.0.2 | 1 row',
            'magnet_ios16': 'iOS 16.1.1 | 1 row',
            'otto_ios17': 'iOS 17.5.1 | 1 row',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 5 rows',
        },
    },
}

import plistlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.webkit_helpers import WebKitOwnerResolver, evidence_path

_COCOA_EPOCH = datetime(2001, 1, 1, tzinfo=timezone.utc)
_STORES = ('GeolocationSites.plist', 'GeolocationSitesV2.plist')


def _challenge_date(value):
    """Return an aware UTC datetime for a plist date or Cocoa seconds, else None."""
    if isinstance(value, datetime):
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return _COCOA_EPOCH + timedelta(seconds=value)
    except (OverflowError, ValueError):
        return None


def _load(path):
    with open(path, 'rb') as handle:
        return plistlib.load(handle)


@artifact_processor
def webkit_geolocation_sites(context):
    files = [str(f) for f in context.get_files_found()]
    stores = sorted(f for f in files if Path(f).name in _STORES)
    resolver = WebKitOwnerResolver(context, files)
    data_list = []
    sources = []
    for path in stores:
        try:
            sites = _load(path)
        except (OSError, plistlib.InvalidFileException, ValueError, TypeError, OverflowError, ExpatError,
                AttributeError) as ex:
            logfunc(f'Geolocation sites: could not read {evidence_path(context, path)}: {type(ex).__name__}')
            continue
        if not isinstance(sites, dict):
            logfunc(f'Geolocation sites: {evidence_path(context, path)} is not a dictionary')
            continue
        name, identifier = resolver.resolve(path)[:2]
        sources.append(path)
        for site, record in sites.items():
            record = record if isinstance(record, dict) else {}
            count = record.get('ChallengeCount', '')
            data_list.append((
                _challenge_date(record.get('ChallengeDate')) or '',
                str(site),
                count if isinstance(count, int) and not isinstance(count, bool) else str(count),
                name, identifier, Path(path).name,
            ))
    data_list.sort(key=lambda row: (row[0] == '', row[0] or _COCOA_EPOCH))
    data_headers = (
        ('Challenge Date', 'datetime'), 'Site (as stored)', 'Challenge Count (as stored)',
        'Application', 'Identifier', 'Store File',
    )
    return data_headers, data_list, '\n'.join(sources)
