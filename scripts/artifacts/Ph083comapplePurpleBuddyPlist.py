__artifacts_v2__ = {
    "Ph083ComApplePurpleBuddyPlist": {
        "name": "Ph083-Com-Apple-PurpleBuddy-Plist",
        "description": "Lists the top-level keys of matched com.apple.purplebuddy.plist files, other than "
                 "SetupState, with their values shown as text.",
        "author": "Scott Koenig, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2025-01-05",
        "last_update_date": "2026-12-24",
        "requirements": "Acquisition that contains com.apple.purplebuddy.plist",
        "category": "Photos.sqlite",
        "notes": ("SetupState is shown on the Device details tab of the HTML report and is not in the LAVA "
                 "or TSV output. Values stored as plist dates are UTC and are shown without a zone. Lists "
                 "and dictionaries are shown in Python's text form, where a date reads "
                 "datetime.datetime(...) and is also UTC. Scott Koenig lists a guessedCountry time and a "
                 "SetupLastExit time from this file beside the recorded times of one factory reset and "
                 "setup, on a test device running iOS 14.7. GuessedCountry holds a list of countries and a"
                 " date on hickman_ios13 and hickman_ios14. On abe_ios16, dexter_ios18, felix_ios17, "
                 "fsfull002_ios17, iphone11_ios17 and otto_ios17 it holds a list with one two-letter code "
                 "and no date. What the keys mean is not established here, including which event "
                 "SetupLastExit marks. Reference: "
                 "https://theforensicscooter.com/2022/05/02/photos-sqlite-query-documentation-notable-artifacts/"),
        "paths": ('*/Library/Preferences/com.apple.purplebuddy.plist',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 33 rows",
            "dexter_ios18": "iOS 18.3.2 | 37 rows",
            "felix_ios17": "iOS 17.6.1 | 34 rows",
            "fsfull002_ios17": "iOS 17.1 | 39 rows",
            "hc_ios18_7": "iOS 18.7.8 | 35 rows",
            "iphone11_ios17": "iOS 17.3 | 33 rows",
            "iphone12_ios18": "iOS 18.7 | 35 rows",
            "iphone14plus_ios18": "iOS 18.0 | 34 rows",
            "otto_ios17": "iOS 17.5.1 | 35 rows",
            "abe_ios16": "iOS 16.5 | 36 rows",
            "felix23_ios16": "iOS 16.5 | 29 rows",
            "hickman_ios13": "iOS 13.3.1 | 34 rows",
            "hickman_ios14": "iOS 14.3 | 33 rows",
            "jess_ios15": "iOS 15.0.2 | 36 rows",
            "magnet_ios16": "iOS 16.1.1 | 34 rows",
        }
    }
}

import plistlib
from scripts.ilapfuncs import artifact_processor, logfunc, device_info

@artifact_processor
def Ph083ComApplePurpleBuddyPlist(context):
    files_found = list(dict.fromkeys(str(path) for path in context.get_files_found()))
    data_list = []

    for source_path in files_found:
        with open(source_path, "rb") as fp:
            pl = plistlib.load(fp)
            for key, val in pl.items():

                if key == 'SetupState':
                    logfunc(f"SetupState: {val}")
                    device_info("com.apple.purplebuddy.plist", "SetupState", str(val), source_path)

                else:
                    data_list.append((key, str(val), context.get_relative_path(source_path)))

    data_headers = ('Property', 'Property Value', 'Source File')
    return data_headers, data_list, '\n'.join(files_found)
