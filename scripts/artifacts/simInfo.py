__artifacts_v2__ = {
    "simInfoUUID": {
        "name": "SIM - UUID",
        "description": "SIM personal wallet entries from com.apple.commcenter.data.plist",
        "author": "@abrignoni, Claude", "creation_date": "2026-06-23", "last_update_date": "2026-12-24", "requirements": "none",
        "category": "Device Information", "notes": ("ICCID is the key of the PersonalWallet entry, as stored. On dexter_ios18, falken_ios26 "
                 "and felix_ios17 one key equals the LastKnownICCID value in com.apple.commcenter.plist. "
                 "otto_ios17 also holds a key made only of zeros. What that entry stands for is not "
                 "established. The columns from MDN to CB_Ver show the value stored under the matching key"
                 " (for example label-id-confirmed for Label-ID Confirmed), and what the flags mean is not"
                 " established. A blank cell means the key is absent or empty, not a stored False. "
                 "disabled_src, provisioning, country-iso, formatted-mdn and carrier-name are not "
                 "reported. Timestamp is the entry's ts value, read as Unix time (a 10 digit value as "
                 "seconds) and shown in UTC. The unit is supported by the data: on dexter_ios18, "
                 "falken_ios26 and hc_ios18_7 the newest ts in the file is 2 to 8 seconds before the "
                 "file's modified time. What the time marks is not established. Every "
                 "com.apple.commcenter.data.plist found is read, and Source Path names the file each row "
                 "came from. A file that does not load as a plist is skipped and named in the run log."),
        "paths": ('*/com.apple.commcenter.data.plist',),
        "output_types": "standard", "artifact_icon": "credit-card",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | 4 rows",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | 2 rows",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 2 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 2 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 2 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 2 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 2 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 2 rows",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
        }
    },
    "simInfoLabelStore": {
        "name": "SIM - Unique Label Store",
        "description": "SIM unique label store from com.apple.commcenter.data.plist",
        "author": "@abrignoni, Claude", "creation_date": "2026-06-23", "last_update_date": "2026-12-24", "requirements": "none",
        "category": "Device Information", "notes": ("Timestamp is the entry's ts value, read as Unix time (a 10 digit value as seconds) and "
                 "shown in UTC. The unit is supported by the data. On dexter_ios18 this ts is 1 second "
                 "after the ts of a PersonalWallet entry in the same file. On dexter_ios18, falken_ios26 "
                 "and hc_ios18_7 the newest PersonalWallet ts is 2 to 8 seconds before the file's modified"
                 " time. What the time marks is not established. Every com.apple.commcenter.data.plist "
                 "found is read, and Source Path names the file each row came from. A file that does not "
                 "load as a plist is skipped and named in the run log."),
        "paths": ('*/com.apple.commcenter.data.plist',),
        "output_types": "standard", "artifact_icon": "tag",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 1 row",
            "felix_ios17": "iOS 17.6.1 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | 1 row",
            "hc_ios18_7": "iOS 18.7.8 | 1 row",
            "iphone11_ios17": "iOS 17.3 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 1 row",
            "otto_ios17": "iOS 17.5.1 | 1 row",
            "abe_ios16": "iOS 16.5 | 1 row",
            "felix23_ios16": "iOS 16.5 | 1 row",
            "hickman_ios14": "iOS 14.3 | 1 row",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 1 row",
            "adams_iphone12mini": "iOS 17.1.1 | 1 row",
            "cookbook_ios1751": "iOS 17.5.1 | 1 row",
            "falken_ios26": "iOS 26.2.1 | 1 row",
            "hc_ios17_2": "iOS 17.2.1 | 1 row",
            "hc_ios26": "iOS 26.5.2 | 1 row",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 1 row",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 row",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1 row",
            "hickman_ios15": "iOS 15.3.1 | 1 row",
        }
    }
}

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_plist_file_content, logfunc


def _ts(value):
    if value in ('', None):
        return ''
    try:
        return convert_unix_ts_to_utc(int(value))
    except (ValueError, TypeError):
        return value


def _plists(context):
    """(relative path, plist) for every com.apple.commcenter.data.plist that loads."""
    loaded = []
    source_paths = sorted({str(file_found) for file_found in context.get_files_found()
                           if str(file_found).endswith('com.apple.commcenter.data.plist')})
    for source_path in source_paths:
        relative_path = context.get_relative_path(source_path)
        pl = get_plist_file_content(source_path)  # logs a file it cannot load and returns {}
        if not isinstance(pl, dict):
            logfunc(f'SIM Info: {relative_path} root is not a dictionary, not reported')
        elif pl:
            loaded.append((relative_path, pl))
    return loaded


@artifact_processor
def simInfoUUID(context):
    data_headers = (('Timestamp', 'datetime'), 'ICCID', 'MDN', 'ESIM', 'Type', 'CB_ID', 'No_SRC',
                    'Label-ID', 'Label-ID Confirmed', 'EAP_AKA', 'CB_Ver', 'Source Path')
    data_list = []
    loaded = _plists(context)
    for relative_path, pl in loaded:
        wallet = pl.get('PersonalWallet', {})
        if not isinstance(wallet, dict):
            continue
        for iccid, sim in wallet.items():
            if not isinstance(sim, dict):
                continue
            for z in sim.values():
                if not isinstance(z, dict):
                    continue
                data_list.append((_ts(z.get('ts', '')), iccid, z.get('mdn', ''), z.get('esim', ''),
                                  z.get('type', ''), z.get('cb_id', ''), z.get('no_src', ''),
                                  z.get('label-id', ''), z.get('label-id-confirmed', ''),
                                  z.get('eap_aka', ''), z.get('cb_ver', ''), relative_path))
    return data_headers, data_list, '\n'.join(path for path, _ in loaded)


@artifact_processor
def simInfoLabelStore(context):
    data_headers = (('Timestamp', 'datetime'), 'Tag', 'SIM Label Store ID', 'Text',
                    'Source Path')
    data_list = []
    loaded = _plists(context)
    for relative_path, pl in loaded:
        store = pl.get('unique-sim-label-store', {})
        if not isinstance(store, dict):
            continue
        for store_id, y in store.items():
            if not isinstance(y, dict):
                continue
            data_list.append((_ts(y.get('ts', '')), y.get('tag', ''), store_id,
                              y.get('text', ''), relative_path))
    return data_headers, data_list, '\n'.join(path for path, _ in loaded)
