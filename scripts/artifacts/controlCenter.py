__artifacts_v2__ = {
    "controlCenter": {
        "name": "Control Center Configuration",
        "description": ("Lists the module identifiers stored under the module-identifiers, "
                 "userenabled-fixed-module-identifiers and disabled-module-identifiers keys of the Control"
                 " Center ModuleConfiguration.plist, with each entry's position in its list."),
        "author": "@KevinPagano3, Claude",
        "creation_date": "2024-10-18",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Position is a letter added by this artifact and the entry's place in its stored list, "
                 "counted from 1: A is module-identifiers, U is userenabled-fixed-module-identifiers and D"
                 " is disabled-module-identifiers. Stored List is this artifact's label for that list, not"
                 " the stored key name. Module Identifier is shown as stored; an entry does not show that "
                 "an app with that identifier is installed. In the ControlCenterServices code of iOS 18.2,"
                 " as decompiled by a third party, iOS uses a default list when module-identifiers is "
                 "missing and moves an identifier dropped from that list to disabled-module-identifiers, "
                 "which it sorts by name, so a D position does not show the order in which modules were "
                 "dropped. The same code has a settings migration routine that moves the Home module to "
                 "userenabled-fixed-module-identifiers; where it is called was not found "
                 "(https://raw.githubusercontent.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/ControlCenterServices.framework/CCSModuleSettingsProvider.m)."
                 " An entry does not show that a person chose it."),
        "paths": ('*/mobile/Library/ControlCenter/ModuleConfiguration.plist',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "adjustments",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 5 rows",
            "hickman_ios14": "iOS 14.3 | 8 rows",
            "jess_ios15": "iOS 15.0.2 | 6 rows",
            "hickman_ios15": "iOS 15.3.1 | 7 rows",
            "magnet_ios16": "iOS 16.1.1 | 7 rows",
            "belkactf6_tar": "iOS 16.3 | 7 rows",
            "abe_ios16": "iOS 16.5 | 12 rows",
            "felix23_ios16": "iOS 16.5 | 7 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 8 rows",
            "fsfull002_ios17": "iOS 17.1 | 7 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 8 rows",
            "hc_ios17_2": "iOS 17.2.1 | 7 rows",
            "iphone11_ios17": "iOS 17.3 | 8 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 7 rows",
            "otto_ios17": "iOS 17.5.1 | 13 rows",
            "felix_ios17": "iOS 17.6.1 | 7 rows",
            "iphone14plus_ios18": "iOS 18.0 | 5 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 7 rows",
            "dexter_ios18": "iOS 18.3.2 | 6 rows",
            "iphone12_ios18": "iOS 18.7 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 5 rows",
            "falken_ios26": "iOS 26.2.1 | 5 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 5 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 6 rows",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, get_plist_file_content

@artifact_processor
def controlCenter(context):
    data_list = []
    source_files = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)
        source_files.add(file_found)
        pl = get_plist_file_content(file_found)
            
        for stored_list, key, prefix in [
            ('Module Identifiers (in order)', 'module-identifiers', 'A'),
            ('User Enabled Fixed', 'userenabled-fixed-module-identifiers', 'U'),
            ('Disabled', 'disabled-module-identifiers', 'D')
        ]:
            if key in pl and pl[key]:
                for position, module in enumerate(pl[key], 1):
                    formatted_position = f"{prefix}-{position}"
                    data_list.append((formatted_position, module, stored_list, context.get_relative_path(file_found)))

    data_headers = ('Position', 'Module Identifier', 'Stored List', 'Source File')
    
    return data_headers, data_list, '\n'.join(sorted(source_files))


