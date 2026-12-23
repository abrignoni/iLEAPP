__artifacts_v2__ = {
    "preferencesPlist": {
        "name": "Preferences PList",
        "description": "Extract Device information",
        "author": "@AlexisBrignoni, @G33KF, Claude",
        "creation_date": "2023-09-29",
        "last_update_date": "2026-12-22",
        "version": "0.3",
        "date": "2023-09-30",
        "requirements": "none",
        "category": "Device Information",
        "notes": ("Model is the top-level key of that name, as stored. On abe_ios16 and ctf2020_ios12 it is"
                 " a short code, not the marketing name of the device. Apple's configd source (tag "
                 "configd-1405.100.8, "
                 "https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/SystemConfiguration.fproj/SCPOpen.c#L508-L545)"
                 " compares this key with the hardware model the system reports and, by default, clears "
                 "the configuration it has loaded when they differ. Whether older iOS versions do the same"
                 " was not checked. Local Host Name, Device/Computer Name and Host Name are "
                 "System/Network/HostNames/LocalHostName, System/System/ComputerName and "
                 "System/System/HostName. A key the plist does not hold gives no row and the run log names"
                 " it; a missing key is not evidence that the device had no such name. Only the first "
                 "matching preferences.plist the file search returns is read; if the extraction holds more"
                 " than one, the values in the others are not shown."),
        "paths": ('*preferences/SystemConfiguration/preferences.plist', ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 4 rows",
            "dexter_ios18": "iOS 18.3.2 | 4 rows",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "fsfull002_ios17": "iOS 17.1 | 4 rows",
            "hc_ios18_7": "iOS 18.7.8 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | 4 rows",
            "iphone12_ios18": "iOS 18.7 | 4 rows",
            "iphone14plus_ios18": "iOS 18.0 | 4 rows",
            "otto_ios17": "iOS 17.5.1 | 4 rows",
            "abe_ios16": "iOS 16.5 | 4 rows",
            "felix23_ios16": "iOS 16.5 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 4 rows",
            "hickman_ios14": "iOS 14.3 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | 4 rows",
            "magnet_ios16": "iOS 16.1.1 | 4 rows",
        }
    }
}


import plistlib
from scripts.ilapfuncs import artifact_processor, device_info, logfunc

# Where each row is read from, from the plist root
_ROWS = (('Model', ('Model',)),
         ('Local Host Name', ('System', 'Network', 'HostNames', 'LocalHostName')),
         ('Device/Computer Name', ('System', 'System', 'ComputerName')),
         ('Host Name', ('System', 'System', 'HostName')))


def _at(value, keys):
    """The value under the nested keys, or None when a level is missing or is not a dictionary."""
    for key in keys:
        if not isinstance(value, dict) or key not in value:
            return None
        value = value[key]
    return value


@artifact_processor
def preferencesPlist(context):
    data_list = []
    source_path = str(context.get_files_found()[0])
    with open(source_path, "rb") as fp:
        pl = plistlib.load(fp)
        # A key the plist lacks gives no row and a log line, instead of a KeyError that loses the other rows
        for label, keys in _ROWS:
            value = _at(pl, keys)
            if value is None:
                logfunc(f'preferences.plist holds no {"/".join(keys)}: no {label} row')
                continue
            data_list.append((label, value))
            device_info("Device Information", label, value, source_path)

    data_headers = ('Property','Property Value' )
    return data_headers, data_list, source_path
