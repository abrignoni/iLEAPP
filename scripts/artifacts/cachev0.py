__artifacts_v2__ = {
    "cachev0": {
        "name": "Image cacheV0",
        "description": "Images stored in the cache table of cacheV0.db files. The file is matched by name "
                       "anywhere in the extraction, and Source DB gives its path.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2024-02-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "App Data Stores",
        "notes": ("The cache table held only an ID and the image data on the 11 sample images. A row gives "
                 "no time and no source address, and this artifact does not establish when an image was "
                 "cached, where it came from or whether it was displayed. Each row is one stored blob, and"
                 " the same image can be on more than one row: abe_ios16 has 269 rows and 255 distinct "
                 "images by hash, iphone11_ios17 has 79 and 61. Identical images share one exported media "
                 "file, so use Source DB to see which database a row came from. A HEIC image is exported "
                 "as a converted JPEG or PNG copy, so that file is not the stored data (2 on dexter_ios18, "
                 "1 on hill_iphone15pro_ios26, exported as PNG). If it cannot be converted, the stored "
                 "data is exported and the log says so. On the sample images every database was in the "
                 "container of a Google app."),
        "paths": ('*/cacheV0.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
        "sample_data": {
            "hickman_ios15": "iOS 15.3.1 | com.google.Dynamite, com.google.GVDialer | 16 rows",
            "hc_ios17_2": "iOS 17.2.1 | com.google.Dynamite | 58 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | com.google.Drive, com.google.Gmail, com.google.photos | 29 rows",
            "ctf2020_ios12": "iOS 12.4 | com.google.Drive, com.google.Gmail | 36 rows",
            "dexter_ios18": "iOS 18.3.2 | Gmail - Email by Google 6.0.250915 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | Google Docs 1.2026.23106, Google Drive 4.2615.41600 | 1 row",
            "iphone11_ios17": "iOS 17.3 | Google Chat 0.390, Google Voice 23.47, Gmail - Email by Google 6.0.231127 | 79 rows",
            "otto_ios17": "iOS 17.5.1 | Google Drive 4.2430.11801 | 11 rows",
            "iphone14plus_ios18": "iOS 18.0 | Google Sheets 1.2025.49102 | 0 rows",
            "abe_ios16": "iOS 16.5 | Google Drive 4.2023.24204, Google Photos 6.22.0 | 269 rows",
            "magnet_ios16": "iOS 16.1.1 | Google Docs: Sync, Edit, Share 1.2022.48202, Google Drive 4.2022.48200, Google Photos 6.17.0 | 5 rows",
        },
    }
}

from scripts.filetype import guess_extension
from scripts.ilapfuncs import (
    open_sqlite_db_readonly,
    check_in_embedded_media,
    artifact_processor,
)

@artifact_processor
def cachev0(context):
    data_headers = ('ID', ('Media', 'media'), 'Source DB')
    data_list = []
    source_paths = set()
    for file_found in context.get_files_found():
        file_found = str(file_found)

        if file_found.endswith('cacheV0.db'):
            source_paths.add(file_found)
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            cursor.execute('''
            SELECT
            id,
            data 
            FROM cache
            ''')
        
            all_rows = cursor.fetchall()
            
            for row in all_rows:
                # Without an extension the helper uses a name under 5 characters as one; the name is the ID.
                extension = guess_extension(row[1]) or 'bin'
                media_ref = check_in_embedded_media(
                    file_found, row[1], str(row[0]), force_extension=extension)
                if media_ref:
                    data_list.append((row[0], media_ref, context.get_relative_path(file_found)))
            
    return data_headers, data_list, '\n'.join(sorted(source_paths))
