__artifacts_v2__ = {
    "get_appItunesmeta": {
        "name": "Apps - Itunes Metadata",
        "description": "Selected values from each iTunesMetadata.plist found and the installDate from the "
                       "BundleMetadata.plist beside it",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-10-04",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Account Apple ID and Purchaser ID are the AppleID and PurchaserID values under "
                 "accountInfo in com.apple.iTunesStore.downloadInfo, and the sideLoadedDeviceBasedVPP "
                 "column is the key of that name. PurchaserID is an integer and sideLoadedDeviceBasedVPP "
                 "a true or false value; none of the three is interpreted. What they establish, "
                 "including who downloaded the app, is not sourced here. In the sample images PurchaserID "
                 "was present wherever AppleID was, held one value per image and equalled the DSPersonID "
                 "beside it, and sideLoadedDeviceBasedVPP was never True. The DownloaderID beside them "
                 "was 0 in every file that holds it and is not reported. Installed Date is the "
                 "installDate of the BundleMetadata.plist, a plist date read as UTC, and is blank where "
                 "that file or value is missing. A row is a metadata file, not proof that the app is "
                 "installed: on abe_ios16, 5 of the 58 files are under Backup/AppPlaceholders and 1 is "
                 "under Media/Books/Purchases. App Purchase Date is the purchaseDate under "
                 "com.apple.iTunesStore.downloadInfo, and App Release Date is the top-level releaseDate. "
                 "In the 582 iTunesMetadata.plist files of the corpus images listed below, each value "
                 "present is ISO 8601 text ending in Z, read as UTC, except one purchaseDate stored as a "
                 "plist date (abe_ios16), also read as UTC. A value that carries no offset, or that does "
                 "not parse as a date, is left blank. No file in ctf2020_ios12 carries releaseDate, so "
                 "App Release Date is blank on all 53 rows there. The same goes for "
                 "bundleShortVersionString (Version Number) and isFactoryInstall (Factory Install) "
                 "there.",
        "paths": ('*/iTunesMetadata.plist', '*/BundleMetadata.plist',),
        "output_types": "standard",
        "artifact_icon": "apps",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 53 rows",
            "dexter_ios18": "iOS 18.3.2 | 49 rows",
            "felix_ios17": "iOS 17.6.1 | 32 rows",
            "fsfull002_ios17": "iOS 17.1 | 47 rows",
            "hc_ios18_7": "iOS 18.7.8 | 30 rows",
            "iphone11_ios17": "iOS 17.3 | 57 rows",
            "iphone12_ios18": "iOS 18.7 | 45 rows",
            "iphone14plus_ios18": "iOS 18.0 | 17 rows",
            "otto_ios17": "iOS 17.5.1 | 45 rows",
            "abe_ios16": "iOS 16.5 | 58 rows",
            "felix23_ios16": "iOS 16.5 | 24 rows",
            "hickman_ios13": "iOS 13.3.1 | 38 rows",
            "hickman_ios14": "iOS 14.3 | 42 rows",
            "jess_ios15": "iOS 15.0.2 | 12 rows",
            "magnet_ios16": "iOS 16.1.1 | 33 rows",
        }
    }
}

import pathlib
import os
from datetime import datetime, timezone
from scripts.ilapfuncs import artifact_processor, convert_time_obj_to_utc, convert_plist_date_to_utc, get_plist_file_content


def _metadata_date(value):
    """UTC datetime for an iTunesMetadata purchaseDate or releaseDate, or '' when no instant is stated.

    Both are ISO 8601 text ending in Z in the corpus images checked. A plist <date>, which
    plistlib loads as a datetime, is UTC.
    """
    if isinstance(value, datetime):
        return convert_plist_date_to_utc(value)
    try:
        parsed = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return ''
    return parsed.astimezone(timezone.utc) if parsed.tzinfo else ''

@artifact_processor
def get_appItunesmeta(context):
    data_list = []       
    source_dirs = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)

        if file_found.endswith('iTunesMetadata.plist'):
            # with open(file_found, "rb") as fp:
            #     if sys.version_info >= (3, 9):
            #         plist = plistlib.load(fp)
            #     else:
            #         plist = biplist.readPlist(fp)
            
            plist = get_plist_file_content(file_found)
            
            # Check if plist is a valid parseable object
            if not plist or not isinstance(plist, dict):
                continue
            source_dirs.add(os.path.dirname(file_found))
                
            purchasedate = _metadata_date(plist.get('com.apple.iTunesStore.downloadInfo', {}).get('purchaseDate'))
            
            bundleid = plist.get('softwareVersionBundleId', '')
            itemname = plist.get('itemName', '')
            artistname = plist.get('artistName', '')
            versionnum = plist.get('bundleShortVersionString', '')
            account = plist.get('com.apple.iTunesStore.downloadInfo', {}).get('accountInfo', {})
            appleid = account.get('AppleID', '')
            purchaserid = account.get('PurchaserID', '')
            genre = plist.get('genre', '')
            factoryinstall = plist.get('isFactoryInstall', '')
            appreleasedate = _metadata_date(plist.get('releaseDate'))
            sourceapp = plist.get('sourceApp', '')
            sideloaded = plist.get('sideLoadedDeviceBasedVPP', '')
            variantid = plist.get('variantID', '')
            
            p = pathlib.Path(file_found)
            parent = p.parent
            parent = str(parent)

            itunes_metadata_path = (os.path.join(parent, "BundleMetadata.plist"))
            if os.path.exists(itunes_metadata_path):
                #with open(itunes_metadata_path, 'rb') as f:
                deserialized_plist = get_plist_file_content(itunes_metadata_path)
                # Check if deserialized_plist is a valid parseable object
                if not deserialized_plist or not isinstance(deserialized_plist, dict):
                    install_date = ''
                else:
                    install_date = deserialized_plist.get('installDate', '')
                    #print(install_date, type(install_date))
                    if isinstance(install_date, datetime):
                        install_date = convert_time_obj_to_utc(install_date)
            else:
                install_date = ''
    
            data_list.append((install_date, purchasedate, appreleasedate, bundleid, itemname, artistname, versionnum, appleid, purchaserid, genre, factoryinstall, sourceapp, sideloaded, variantid, context.get_relative_path(parent)))   

    data_headers = (
        ('Installed Date','datetime'), 
        ('App Purchase Date','datetime'),
        ('App Release Date', 'datetime'),
        'Bundle ID', 
        'Item Name', 
        'Artist Name', 
        'Version Number', 
        'Account Apple ID',
        'Purchaser ID',
        'Genre', 
        'Factory Install', 
        'Source App', 
        'sideLoadedDeviceBasedVPP (as stored)',
        'Variant ID', 
        'Source File Location')
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
        


    