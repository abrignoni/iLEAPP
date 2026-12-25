__artifacts_v2__ = {
    "mediaLibrary": {
        "name": "Media Library",
        "description": "Media items (music, video, podcasts, e-books) from MediaLibrary.sqlitedb",
        "author": "@ydkhatri, Claude",
        "creation_date": "2023-11-21",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": ("One row per media item. An item can hold more than one artwork token; Artwork shows the "
                 "token text of all of them, not a picture, separated by ' | ' and ordered by "
                 "artwork_source_type. The counts below are items on the nine images in sample_data that "
                 "hold any (4785 items). Media Kind is item_extra.media_kind as stored. Public notes on "
                 "the iOS 27 library say it is 1 for songs "
                 "(https://github.com/fbiba/rustunes/blob/1cfb4db3e598515e43d101891d53c71943461d89/docs/04-media-library-database.md#L189);"
                 " the other values are not established here. Value 1 was on 4664 items, whose File Format"
                 " was m4a or blank; value 4 on 113, all with base_location path Podcasts and a feed_url; "
                 "value 0 on 4, all with File Format .epub; value 33 on 4, all with File Format m4v. Album"
                 " Name, Album Artist, Item Artist, Composer and Genre are read through the item row's own"
                 " album_pid, album_artist_pid, item_artist_pid, composer_pid and genre_id. Every non-zero"
                 " value resolved to a row; composer_pid was 0 on 683 items and genre_id on 113, and those"
                 " cells are blank. Item Artist differed from Album Artist on 244 items. Date Purchased is"
                 " item_store.date_purchased read as seconds from 2001-01-01 UTC. The MusicLibrary code of"
                 " iOS 18.2, as decompiled by a third party, subtracts 978307200 from a purchase date it "
                 "imports (ML3DAAPTrackImportItem::getIntegerValue, "
                 "https://raw.githubusercontent.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/PrivateFrameworks/MusicLibrary.framework/MusicLibrary.m)."
                 " The 4 items with a value (abe_ios16) have the same time in item.date_added and "
                 "item_extra.date_modified, so what event it marks is not established. Date Added is "
                 "item.date_added, Date Downloaded is item.date_downloaded and Last Played is "
                 "item_stats.date_played, also read as seconds from 2001-01-01 UTC. The MediaPlayer code "
                 "of iOS 18.2, from the same decompile, reads its date added, date downloaded and date "
                 "played properties as seconds from that date and names them, for songs, library added "
                 "date, downloaded date and last device playback date "
                 "(https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/Frameworks/MediaPlayer.framework/MediaPlayer.m#L11459"
                 " and "
                 "https://github.com/EthanArbuckle/iPhone17-1_18.2_22C152_Restore/blob/e26ed4563f78871c59d2d96856756a65d62517e5/System/Library/Frameworks/MediaPlayer.framework/MediaPlayer.m#L57686)."
                 " A stored 0 is shown blank in all four. 62 of the 947 items with a Last Played have no "
                 "File. The public iOS 27 notes describe a sync operation that carries a played date with "
                 "the track "
                 "(https://github.com/fbiba/rustunes/blob/1cfb4db3e598515e43d101891d53c71943461d89/docs/04-media-library-database.md#L1055),"
                 " so Last Played does not by itself show that the item was played on this device. On the "
                 "113 items with Media Kind 4, Date Added equals item_store.date_released, so there it "
                 "does not show when the item was added. Date Downloaded was set on the 1211 items that "
                 "have a File and on no other. 904 of those items have the Folder Music/Cache or "
                 "Music/Cache_LoFi, and the public iOS 27 notes describe one played item whose download "
                 "time was the time of the play "
                 "(https://github.com/fbiba/rustunes/blob/1cfb4db3e598515e43d101891d53c71943461d89/docs/04-media-library-database.md#L150),"
                 " so the time does not show that a person chose to download the item; on 170 items the "
                 "stored Last Played is earlier than the stored Date Downloaded. The iOS 12.4 schema has "
                 "no date_downloaded, so the column would be blank there; the iOS 12.4 image holds no "
                 "items. Play Count is item_stats.play_count_user and Recent Play Count is "
                 "item_stats.play_count_recent, both as stored. The public iOS 27 notes call the first the"
                 " lifetime count. They saw the second go back to 0 after a computer sync, on tracks a "
                 "computer had sent "
                 "(https://github.com/fbiba/rustunes/blob/1cfb4db3e598515e43d101891d53c71943461d89/docs/04-media-library-database.md#L1057-L1070)."
                 " The reset code they describe covers only items with a non-zero item_store.sync_id. That"
                 " value is 0 on all 4785 items here, so this reset is not shown to be the reason for a 0."
                 " What period Recent Play Count covers is not established. Read the two together: each of"
                 " the 947 items with a Last Played had at least one above 0, but on 223 of them Play "
                 "Count was 0 and on 87 Recent Play Count was 0. Play Count was the lower of the two on "
                 "314 items and the higher on 90, so neither is shown to be the full number of plays. "
                 "Content Rating is item_video.extended_content_rating; it and Movie Information were "
                 "blank on every item. Item Content Rating (as stored) is item_extra.content_rating: 1 on "
                 "672 items, which the public iOS 27 notes call explicit "
                 "(https://github.com/fbiba/rustunes/blob/1cfb4db3e598515e43d101891d53c71943461d89/docs/04-media-library-database.md#L379),"
                 " 2 on 29, whose meaning is not established here, and 0 on the rest. File is a file name "
                 "and Folder is the item's base_location path, under private/var/mobile/Media. Both were "
                 "blank on 3574 items, 3567 of which have a File Size, so a size does not show that a file"
                 " name is recorded. On the six images whose archive times were compared (abe_ios16, "
                 "hc_ios17_2, iphone11_ios17, otto_ios17, dexter_ios18 and wilkerson_iphone16_ios26) the "
                 "named file was in the extraction for 521 of 960 items. For 503 of those Date Downloaded "
                 "was within a minute of the time the archive stores for that file; for 12 the file time "
                 "was three days or more later. Item ID is item_store.store_item_id, not the database's "
                 "own item_pid. Play Count, Recent Play Count, Media Kind, Total Time (ms), File Size, "
                 "Year, Track Number, Item Content Rating (as stored), Account ID, Item ID and Purchase "
                 "History ID default to 0 in the schema of those nine images, so a 0 there may mean no "
                 "value was recorded. Stored values not reported here include item_store.date_released "
                 "(not 0 on 4781 items), item_extra.date_modified (2243), item_stats.date_accessed (1518),"
                 " item_stats.has_been_played (667), item_stats.date_skipped (46) and the skip counts."),
        "paths": ('**/[Mm]edia[Ll]ibrary.sqlitedb*',),
        "output_types": "standard",
        "artifact_icon": "music",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 0 rows; item table empty",
            "hickman_ios13": "iOS 13.3.1 | 265 rows",
            "hickman_ios14": "iOS 14.3 | 630 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows; item table empty",
            "hickman_ios15": "iOS 15.3.1 | 686 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows; item table empty",
            "belkactf6_tar": "iOS 16.3 | 0 rows; item table empty",
            "abe_ios16": "iOS 16.5 | 9 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows; item table empty",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows; item table empty",
            "fsfull002_ios17": "iOS 17.1 | 0 rows; item table empty",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows; item table empty",
            "hc_ios17_2": "iOS 17.2.1 | 5 rows",
            "iphone11_ios17": "iOS 17.3 | 837 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows; item table empty",
            "otto_ios17": "iOS 17.5.1 | 7 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows; item table empty",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows; item table empty",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows; item table empty",
            "dexter_ios18": "iOS 18.3.2 | 1099 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows; item table empty",
            "hc_ios18_7": "iOS 18.7.8 | 0 rows; item table empty",
            "falken_ios26": "iOS 26.2.1 | 0 rows; item table empty",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 0 rows; item table empty",
            "hc_ios26": "iOS 26.5.2 | 0 rows; item table empty",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 1247 rows"
        }
    },
    "mediaLibraryInfo": {
        "name": "Media Library - Database Properties",
        "description": "Key/value rows from the MediaLibrary.sqlitedb _MLDatabaseProperties table",
        "author": "@ydkhatri, Claude",
        "creation_date": "2023-11-21",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": ("Every key/value row in the table is reported, text as stored and binary values as hex. "
                 "On the images in sample_data the only binary value was the 4 bytes under "
                 "MLSortMapUnicodeVersion, and the table held between 8 and 37 keys. Public notes describe"
                 " some of the keys, among them MLSortMapUnicodeVersion, the version of the text sorting "
                 "data the library was built with "
                 "(https://github.com/fbiba/rustunes/blob/1cfb4db3e598515e43d101891d53c71943461d89/docs/09-ios-updates-and-database-versions.md#L195)."
                 " The meaning of the other keys is not established here."),
        "paths": ('**/[Mm]edia[Ll]ibrary.sqlitedb*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "info-circle",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 20 rows",
            "hickman_ios13": "iOS 13.3.1 | 31 rows",
            "hickman_ios14": "iOS 14.3 | 31 rows",
            "jess_ios15": "iOS 15.0.2 | 11 rows",
            "hickman_ios15": "iOS 15.3.1 | 29 rows",
            "magnet_ios16": "iOS 16.1.1 | 12 rows",
            "belkactf6_tar": "iOS 16.3 | 20 rows",
            "abe_ios16": "iOS 16.5 | 22 rows",
            "felix23_ios16": "iOS 16.5 | 18 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 12 rows",
            "fsfull002_ios17": "iOS 17.1 | 18 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 13 rows",
            "hc_ios17_2": "iOS 17.2.1 | 21 rows",
            "iphone11_ios17": "iOS 17.3 | 37 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 20 rows",
            "otto_ios17": "iOS 17.5.1 | 19 rows",
            "felix_ios17": "iOS 17.6.1 | 19 rows",
            "iphone14plus_ios18": "iOS 18.0 | 8 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 12 rows",
            "dexter_ios18": "iOS 18.3.2 | 35 rows",
            "iphone12_ios18": "iOS 18.7 | 8 rows",
            "hc_ios18_7": "iOS 18.7.8 | 13 rows",
            "falken_ios26": "iOS 26.2.1 | 8 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 17 rows",
            "hc_ios26": "iOS 26.5.2 | 13 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 37 rows"
        }
    }
}

import sqlite3

from scripts.ilapfuncs import (artifact_processor, does_column_exist_in_db,
                               get_sqlite_db_records, logfunc)

# A date column holds 0 when no time is stored.
_MEDIA_QUERY = '''
SELECT
    datetime(nullif(sta.date_played, 0) + 978307200, 'unixepoch'),
    datetime(nullif({downloaded}, 0) + 978307200, 'unixepoch'),
    datetime(nullif(ite.date_added, 0) + 978307200, 'unixepoch'),
    datetime(nullif(sto.date_purchased, 0) + 978307200, 'unixepoch'),
    sta.play_count_user, sta.play_count_recent,
    ext.title, ext.media_kind, itep.format,
    ext.location, bas.path, ext.total_time_ms, ext.file_size, ext.year,
    alb.album, alba.album_artist, itea.item_artist, com.composer, gen.genre,
    ite.track_number,
    (SELECT group_concat(artwork_token, ' | ') FROM (
        SELECT artwork_token FROM artwork_token WHERE entity_pid = sto.item_pid
        ORDER BY artwork_source_type, artwork_token)),
    itev.extended_content_rating, ext.content_rating, itev.movie_info,
    ext.description_long, sto.account_id,
    sto.store_item_id, sto.purchase_history_id, ext.copyright
FROM item_extra ext
JOIN item_store sto USING (item_pid)
JOIN item ite USING (item_pid)
LEFT JOIN item_stats sta USING (item_pid)
LEFT JOIN item_playback itep USING (item_pid)
LEFT JOIN base_location bas ON ite.base_location_id = bas.base_location_id
LEFT JOIN item_video itev USING (item_pid)
LEFT JOIN album alb ON ite.album_pid = alb.album_pid
LEFT JOIN album_artist alba ON ite.album_artist_pid = alba.album_artist_pid
LEFT JOIN item_artist itea ON ite.item_artist_pid = itea.item_artist_pid
LEFT JOIN composer com ON ite.composer_pid = com.composer_pid
LEFT JOIN genre gen ON ite.genre_id = gen.genre_id
'''


def _find_db(context):
    # The file is named MediaLibrary.sqlitedb on every tested image. Match without
    # regard to case so a differently-cased path cannot silently yield no rows, and
    # so the -wal and -shm siblings the glob also returns are skipped.
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.lower().endswith('medialibrary.sqlitedb'):
            return file_found
    return ''


@artifact_processor
def mediaLibrary(context):
    data_headers = (
        ('Last Played', 'datetime'), ('Date Downloaded', 'datetime'), ('Date Added', 'datetime'),
        ('Date Purchased', 'datetime'), ('Play Count', 'number'), ('Recent Play Count', 'number'),
        'Title', 'Media Kind', 'File Format', 'File', 'Folder', 'Total Time (ms)',
        'File Size', 'Year', 'Album Name', 'Album Artist', 'Item Artist', 'Composer', 'Genre',
        'Track Number', 'Artwork', 'Content Rating',
        'Item Content Rating (as stored)', 'Movie Information', 'Description', 'Account ID',
        'Item ID', 'Purchase History ID', 'Copyright')
    data_list = []
    source_path = _find_db(context)
    if not source_path:
        return data_headers, data_list, ''

    try:
        # The iOS 12.4 schema has no item.date_downloaded.
        downloaded = ('ite.date_downloaded'
                      if does_column_exist_in_db(source_path, 'item', 'date_downloaded') else 'NULL')
        rows = get_sqlite_db_records(source_path, _MEDIA_QUERY.format(downloaded=downloaded))
    except sqlite3.Error as ex:
        logfunc(f'Error reading Media Library: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    for row in rows:
        data_list.append(tuple(row))

    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def mediaLibraryInfo(context):
    data_headers = ('Key', 'Value')
    data_list = []
    source_path = _find_db(context)
    if not source_path:
        return data_headers, data_list, ''

    try:
        rows = get_sqlite_db_records(
            source_path, 'SELECT key, value FROM _MLDatabaseProperties ORDER BY key')
    except sqlite3.Error as ex:
        logfunc(f'Error reading Media Library properties: {ex}')
        return data_headers, data_list, context.get_relative_path(source_path)

    for row in rows:
        value = row[1]
        data_list.append((row[0], value.hex() if isinstance(value, bytes) else value))

    return data_headers, data_list, context.get_relative_path(source_path)
