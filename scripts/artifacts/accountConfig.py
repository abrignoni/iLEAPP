__artifacts_v2__ = {
    'accountConfig': {
        'name': 'Account Exists Plist Keys',
        'description': 'Each key and value in com.apple.accounts.exists.plist.',
        'author': '@AlexisBrignoni',
        'creation_date': '2020-04-30',
        "last_update_date": "2026-12-19",
        'requirements': 'none',
        'category': 'Accounts & Credentials',
        'notes': 'On the images tested, each key began with com.apple.account. followed by a name and '
                 'ended in .exists or .count. Values are reported as stored. What a value flags or counts is not established from a '
                 'source. On abe_ios16, ctf2020_ios12, felix23_ios16, felix_ios17, iphone11_ios17, '
                 'mvs2021_ios14 and otto_ios17, every .exists key held 1 and every .count key held 1 or 2. '
                 'Plist Key is the plist key. On the images tested no key held the identifier of a single account, '
                 'and most key names repeated across images. What the name after com.apple.account. refers '
                 'to is not established from a source. On the images tested no value was a date or time.',
        'paths': ('*/preferences/SystemConfiguration/com.apple.accounts.exists.plist',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'user',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | 26 rows',
            'felix_ios17': 'iOS 17.6.1 | 32 rows',
            'fsfull002_ios17': 'iOS 17.1 | 28 rows',
            'iphone11_ios17': 'iOS 17.3 | 30 rows',
            'otto_ios17': 'iOS 17.5.1 | 30 rows',
            'abe_ios16': 'iOS 16.5 | 30 rows',
            'felix23_ios16': 'iOS 16.5 | 32 rows',
            'hickman_ios13': 'iOS 13.3.1 | 28 rows',
            'hickman_ios14': 'iOS 14.3 | 30 rows',
            'jess_ios15': 'iOS 15.0.2 | 28 rows',
            'magnet_ios16': 'iOS 16.1.1 | 30 rows',
            'mvs2021_ios14': 'iOS 14.4 | 30 rows',
        }
    }
}


from scripts.ilapfuncs import artifact_processor, get_file_path, get_plist_file_content

@artifact_processor
def accountConfig(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'com.apple.accounts.exists.plist')
    data_list = []

    pl = get_plist_file_content(source_path)
    for key, val in pl.items():
        data_list.append((key, val))

    data_headers = ('Plist Key', 'Stored Value')
    return data_headers, data_list, source_path
