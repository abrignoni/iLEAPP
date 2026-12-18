__artifacts_v2__ = {
    'locationdWifiLocations': {
        'name': 'Locationd Cache - Wi-Fi Locations',
        'description': "Rows of locationd's WifiLocation cache table, with the BSSID and "
                       'coordinates each row stores',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-29',
        'last_update_date': '2026-12-18',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': ("Each row of the WifiLocation table holds an integer MAC column and "
                  "coordinates. The parser shows the MAC integer as six hex octets, high byte "
                  "first, under the header BSSID; BSSID is the parser's label, not a column name. "
                  "The other headers follow the column names. Apple states that Location "
                  "Services uses crowd-sourced Wi-Fi hotspot locations (Reference: Apple, "
                  "'Location Services & Privacy', "
                  "https://www.apple.com/legal/privacy/data/en/location-services/); that page "
                  "does not name this table. A row does not show that the device was at those "
                  "coordinates or connected to that access point. Horizontal Accuracy is reported "
                  "as stored. Some rows hold 0 for both Latitude and Longitude with -1 in "
                  "Horizontal Accuracy, Channel, Score and Reach, and -1000 in Altitude. These "
                  "rows are reported as stored. The meaning of the values is not documented, so "
                  "0, 0 on such a row is not established as a position. Vertical Accuracy can also hold -1. Speed and Course are "
                  "reported as stored and are not converted; they held -1 on every row of the "
                  "tested images and the meaning of that value is not documented. The WifiLocation "
                  "table has an AlsQueryTimestamp column on hill_iphone15pro_ios26, "
                  "wilkerson_iphone16_ios26 and hc_ios26 (iOS 26) and has none on iphone11_ios17 (iOS 17.3) "
                  "and hc_ios18_7; where the column is absent, ALS Query Timestamp is blank. What "
                  "distinguishes it from Timestamp is not documented, so both are converted the "
                  "same way (seconds since 2001, shown in UTC, with a stored value of 0 or less "
                  "left blank) and neither is given a meaning here. The WifiLocation columns "
                  "FenceForeignKey and ZaxisHarvestTraces (where present) are not reported; their "
                  "meaning is not documented."),
        'paths': ('*/root/Library/Caches/locationd/cache_encryptedB.db*',),
        'output_types': 'all',
        'artifact_icon': 'wifi',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 30665 rows',
            'magnet_ios16': 'iOS 16.1.1 | 0 rows; table present and empty',
            'hc_ios18_7': '90783 rows',
            'hc_ios26': '142 rows; gains AlsQueryTimestamp',
        },
    },
    'locationdWifiHarvest': {
        'name': 'Locationd Cache - Associated Wi-Fi Harvest',
        'description': "Rows of locationd's WifiAssociatedApWifiHarvestTable and "
                       "WifiAssociatedApHarvestTable: the MAC value shown as a BSSID, the "
                       "coordinates, the Rssi value and the two time columns converted to UTC",
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-29',
        'last_update_date': '2026-12-18',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': ('Rows are read from WifiAssociatedApWifiHarvestTable and from '
                  'WifiAssociatedApHarvestTable, whichever of the two exists, and from both when '
                  'both do; on the tested images the two have the same columns. Table names the one each row came '
                  'from. Which table holds rows differs by image: on abe_ios16 (iOS 16.5) and '
                  'iphone11_ios17 (iOS 17.3) only WifiAssociatedApHarvestTable exists, on '
                  'hc_ios18_7 both exist and only WifiAssociatedApWifiHarvestTable holds rows, '
                  'and on hill_iphone15pro_ios26, wilkerson_iphone16_ios26 and hc_ios26 (iOS 26) '
                  'both hold rows. What distinguishes the two '
                  'tables is not documented. The table names contain AssociatedAp; what that '
                  'refers to and what causes a row to be written are not established here, so a row is not by itself proof of a connection. '
                  'BSSID is the integer MAC column shown as six hex octets, high byte first; '
                  'the header is the parser\'s label. Whether the coordinates are the position of the device at that time or of the '
                  'access point is not documented. Two timestamps are kept, Timestamp and '
                  'ScanTimestamp; what each marks is not established here. Both are read as '
                  'seconds since 2001 in UTC, and a value of 0 or less in either is left blank. A '
                  'scan timestamp of -1 is reported empty rather '
                  "than converted to a real looking date in 2000; what the value means is not "
                  "documented. The LoiType column is an integer whose values "
                  'are not documented; the tested images held -1 and 0.'),
        'paths': ('*/root/Library/Caches/locationd/cache_encryptedB.db*',),
        'output_types': 'all',
        'artifact_icon': 'router',
        'sample_data': {
            'magnet_ios16': 'iOS 16.1.1 | 0 rows; only WifiAssociatedApHarvestTable present, '
                            'and empty',
            'iphone11_ios17': 'iOS 17.3 | 101 rows, all from WifiAssociatedApHarvestTable; case '
                              'data not committed, see the note on case josh_ios17_ffs',
            'abe_ios16': 'iOS 16.5 | 532 rows, all from WifiAssociatedApHarvestTable',
            'hc_ios18_7': '122 rows, all from WifiAssociatedApWifiHarvestTable',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 71 rows: 66 from '
                                      'WifiAssociatedApWifiHarvestTable, 5 from '
                                      'WifiAssociatedApHarvestTable',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 400 rows: 200 from each table',
            'hc_ios26': '187 rows: 148 from WifiAssociatedApWifiHarvestTable, 39 from '
                        'WifiAssociatedApHarvestTable',
        },
    },
    'locationdCellLocations': {
        'name': 'Locationd Cache - Cell Locations',
        'description': "Cell identifiers and coordinates stored in locationd's cell location "
                       'cache, across the ten cell tables this parser reads (CellLocation, '
                       'LteCellLocation, NrCellLocation, ScdmaCellLocation, CdmaCellLocation and '
                       'the Local variant of each)',
        'author': '@AlexisBrignoni, Codex',
        'creation_date': '2026-07-29',
        'last_update_date': '2026-12-18',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': ("A row holds cell identifiers and coordinates from one of the cell tables. "
                  "The identifier columns are folded under shared headers that the parser "
                  "assigns: Area Code holds LAC or TAC, Cell ID holds CI or BSID, Channel holds "
                  "UARFCN, NRARFCN or CHANNEL, and PID / PSC / PN Offset holds PSC, PID or "
                  "PNOFFSET, depending on the table. Apple states that Location Services uses crowd-sourced cell tower locations "
                  "(Reference: Apple, 'Location Services & Privacy', "
                  "https://www.apple.com/legal/privacy/data/en/location-services/); that page does "
                  "not name these tables. A row does not show that the device was at those "
                  "coordinates. Horizontal Accuracy is reported as stored. Values of -1 are reported "
                  "as stored and their meaning is not documented. On the tested images Speed, "
                  "Course and Vertical Accuracy held -1 and Altitude held 0 on every row; Channel "
                  "and PID / PSC / PN Offset held -1 on every row of the tables whose name does "
                  "not end in Local; and Cell ID held -1 on some rows. Some rows hold 0 in both "
                  "coordinates with -1 in Horizontal Accuracy; the meaning is not documented, so "
                  "0, 0 on such a row is not established as a position. The Radio column is a "
                  "label this parser assigns from the source table's name: CellLocation is shown "
                  "as GSM/UMTS, LteCellLocation as LTE, NrCellLocation as 5G NR, ScdmaCellLocation "
                  "as TD-SCDMA and CdmaCellLocation as CDMA, with (Local) added for the tables "
                  "whose name ends in Local. These labels are read from the table names and their "
                  "identifier columns; no Apple source for the mapping is cited. GSM/UMTS, LTE "
                  "and 5G NR rows and their Local counterparts were present on the tested "
                  "images; no TD-SCDMA or CDMA row was. Rows from tables whose name ends in "
                  "Local carry (Local) in Radio; the "
                  'difference from their counterparts is not documented. For the CDMA tables, '
                  'SID, NID, ZONEID and BANDCLASS are kept in Additional Identifiers, and BSID, '
                  'CHANNEL and PNOFFSET are shown under Cell ID, Channel and PID / PSC / PN '
                  'Offset.'),
        'paths': ('*/root/Library/Caches/locationd/cache_encryptedB.db*',),
        'output_types': 'all',
        'artifact_icon': 'antenna-bars-5',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 2060 rows, all LTE; case data not committed, see '
                              'the note on case josh_ios17_ffs',
            'magnet_ios16': 'iOS 16.1.1 | 0 rows',
            'hc_ios18_7': '1090 rows, all LTE',
            'hc_ios26': '450 rows, all LTE; columns of the tables read are unchanged',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | 5567 rows: 4316 5G NR, 1213 LTE, 22 5G NR '
                                      '(Local), 16 LTE (Local)',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | 9474 rows: 7052 5G NR, 2371 LTE, 41 5G NR '
                                        '(Local), 10 LTE (Local)',
        },
    },
    'locationdWifiTiles': {
        'name': 'Locationd Cache - Wi-Fi Tiles',
        'description': "Rows of locationd's WifiTileHeader table, with the SouthwestLatitude and "
                       'SouthwestLongitude values, the delta values and the GenerationTimestamp and '
                       'AccessTimestamp columns each row stores',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-29',
        'last_update_date': '2026-12-18',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': ("Each row is a row of the WifiTileHeader table; the column names are the only "
                  "labels used here. Access Timestamp and Generation Timestamp are the "
                  "AccessTimestamp and GenerationTimestamp columns read as seconds since 2001 in "
                  "UTC, with a value of 0 or less left blank; what each marks is not established "
                  "here, and neither is shown to be the time the device used the tile. Southwest Latitude and Southwest "
                  "Longitude are the SouthwestLatitude and SouthwestLongitude columns, so by "
                  "name the coordinates are a corner rather than a centre, and no KML is written "
                  "for this artifact; Delta Latitude and Delta Longitude are reported as stored "
                  "and by name give the extent from that corner. The GizmoSyncTimestamp column "
                  "is not reported; it held 0 on every row of the tested images."),
        'paths': ('*/root/Library/Caches/locationd/cache_encryptedB.db*',),
        'output_types': 'all',
        'artifact_icon': 'grid-dots',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 89 rows; case data not committed, see the note on '
                              'case josh_ios17_ffs',
            'magnet_ios16': 'iOS 16.1.1 | 0 rows',
            'hc_ios18_7': '180 rows',
            'hc_ios26': '74 rows; schema unchanged',
        },
    },
}

from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, does_table_exist_in_db, \
    convert_cocoa_core_data_ts_to_utc

# Cell tables share a layout apart from the identifier columns. Each entry maps a
# table to the radio label and the columns that carry the area, cell, channel and
# physical identifiers for that radio.
CELL_TABLES = (
    ('CellLocation', 'GSM/UMTS', 'LAC', 'CI', 'UARFCN', 'PSC', ()),
    ('CellLocationLocal', 'GSM/UMTS (Local)', 'LAC', 'CI', 'UARFCN', 'PSC', ()),
    ('LteCellLocation', 'LTE', 'TAC', 'CI', 'UARFCN', 'PID', ()),
    ('LteCellLocationLocal', 'LTE (Local)', 'TAC', 'CI', 'UARFCN', 'PID', ()),
    ('NrCellLocation', '5G NR', 'TAC', 'CI', 'NRARFCN', 'PID', ()),
    ('NrCellLocationLocal', '5G NR (Local)', 'TAC', 'CI', 'NRARFCN', 'PID', ()),
    ('ScdmaCellLocation', 'TD-SCDMA', 'LAC', 'CI', 'UARFCN', 'PSC', ()),
    ('ScdmaCellLocationLocal', 'TD-SCDMA (Local)', 'LAC', 'CI', 'UARFCN', 'PSC', ()),
    ('CdmaCellLocation', 'CDMA', None, 'BSID', 'CHANNEL', 'PNOFFSET',
     ('SID', 'NID', 'ZONEID', 'BANDCLASS')),
    ('CdmaCellLocationLocal', 'CDMA (Local)', None, 'BSID', 'CHANNEL', 'PNOFFSET',
     ('SID', 'NID', 'ZONEID', 'BANDCLASS')),
)


HARVEST_TABLES = ('WifiAssociatedApWifiHarvestTable', 'WifiAssociatedApHarvestTable')


def _timestamp(value):
    """Convert a Cocoa timestamp, treating the -1 sentinel as no value.

    A stored -1 (also seen in speed and course, meaning not documented) would
    convert to 2000-12-31, a real looking date, so values of 0 or less are left
    empty instead.
    """
    if value is None or value == '' or value <= 0:
        return ''
    return convert_cocoa_core_data_ts_to_utc(value)


def _mac(value):
    """Format the integer BSSID as a colon separated MAC address."""
    if value is None or value == '':
        return ''
    try:
        number = int(value)
    except (TypeError, ValueError):
        return value
    return ':'.join(f'{(number >> shift) & 0xFF:02x}' for shift in (40, 32, 24, 16, 8, 0))


@artifact_processor
def locationdWifiLocations(context):
    source_path = get_file_path(context.get_files_found(), 'cache_encryptedB.db')
    data_list = []
    data_headers = (
        ('Timestamp', 'datetime'), ('ALS Query Timestamp', 'datetime'), 'Latitude',
        'Longitude', 'BSSID', 'Horizontal Accuracy', 'Altitude', 'Vertical Accuracy',
        'Speed', 'Course', 'Channel', 'Confidence', 'Score', 'Reach', 'Info Mask')
    if not source_path:
        return data_headers, data_list, ''
    if not does_table_exist_in_db(source_path, 'WifiLocation'):
        return data_headers, data_list, source_path

    # AlsQueryTimestamp is present on some images and not others (seen on iOS 26),
    # so the column list is built from the table rather than hardcoded.
    wanted = ('Timestamp', 'AlsQueryTimestamp', 'Latitude', 'Longitude', 'MAC',
              'HorizontalAccuracy', 'Altitude', 'VerticalAccuracy', 'Speed', 'Course',
              'Channel', 'Confidence', 'Score', 'Reach', 'InfoMask')
    available = {record['name'] for record in
                 get_sqlite_db_records(source_path, 'PRAGMA table_info(WifiLocation)')}
    columns = ', '.join(name for name in wanted if name in available)
    query = f'''
    SELECT {columns}
    FROM WifiLocation
    ORDER BY Timestamp, WifiLocation.rowid
    '''

    for record in get_sqlite_db_records(source_path, query):
        keys = record.keys()
        data_list.append((
            _timestamp(record['Timestamp']),
            _timestamp(record['AlsQueryTimestamp']) if 'AlsQueryTimestamp' in keys else '',
            record['Latitude'],
            record['Longitude'],
            _mac(record['MAC']),
            record['HorizontalAccuracy'],
            record['Altitude'],
            record['VerticalAccuracy'],
            record['Speed'],
            record['Course'],
            record['Channel'],
            record['Confidence'],
            record['Score'],
            record['Reach'],
            record['InfoMask'],
        ))

    return data_headers, data_list, source_path


@artifact_processor
def locationdWifiHarvest(context):
    source_path = get_file_path(context.get_files_found(), 'cache_encryptedB.db')
    data_list = []
    data_headers = (
        ('Timestamp', 'datetime'), ('Scan Timestamp', 'datetime'), 'Latitude', 'Longitude',
        'BSSID', 'RSSI', 'Channel', 'Horizontal Accuracy', 'Altitude', 'Vertical Accuracy',
        'LOI Type', 'Table')
    if not source_path:
        return data_headers, data_list, ''

    # Both tables have the same columns. Images differ in which one exists and
    # which one holds rows, so every one present is read and its rows named.
    rows = []
    for table in HARVEST_TABLES:
        if not does_table_exist_in_db(source_path, table):
            continue
        query = f'''
        SELECT Timestamp, ScanTimestamp, Latitude, Longitude, MAC, Rssi, Channel,
               HorizontalAccuracy, Altitude, VerticalAccuracy, LoiType
        FROM {table}
        ORDER BY Timestamp, rowid
        '''
        for record in get_sqlite_db_records(source_path, query):
            rows.append((record['Timestamp'], table, (
                _timestamp(record['Timestamp']),
                _timestamp(record['ScanTimestamp']),
                record['Latitude'],
                record['Longitude'],
                _mac(record['MAC']),
                record['Rssi'],
                record['Channel'],
                record['HorizontalAccuracy'],
                record['Altitude'],
                record['VerticalAccuracy'],
                record['LoiType'],
                table,
            )))

    rows.sort(key=lambda item: (item[0] is None, item[0] or 0, item[1]))
    data_list = [row for _, _, row in rows]
    return data_headers, data_list, source_path


@artifact_processor
def locationdCellLocations(context):
    source_path = get_file_path(context.get_files_found(), 'cache_encryptedB.db')
    data_list = []
    data_headers = (
        ('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Radio', 'MCC', 'MNC',
        'Area Code', 'Cell ID', 'Channel', 'PID / PSC / PN Offset', 'Additional Identifiers',
        'Horizontal Accuracy', 'Altitude', 'Vertical Accuracy', 'Speed', 'Course',
        'Confidence')
    if not source_path:
        return data_headers, data_list, ''

    for table, radio, area, cell, channel, physical, extras in CELL_TABLES:
        if not does_table_exist_in_db(source_path, table):
            continue

        wanted = ['Timestamp', 'Latitude', 'Longitude', 'MCC', 'MNC', cell, channel,
                  physical, 'HorizontalAccuracy', 'Altitude', 'VerticalAccuracy', 'Speed',
                  'Course', 'Confidence']
        if area:
            wanted.append(area)
        wanted.extend(extras)

        # The CDMA tables have no MNC, and columns have moved before now, so ask
        # the table which of these it actually has.
        available = {record['name'] for record in
                     get_sqlite_db_records(source_path, f'PRAGMA table_info({table})')}
        columns = ', '.join(name for name in dict.fromkeys(wanted) if name in available)

        query = f'SELECT {columns} FROM {table}'
        for record in get_sqlite_db_records(source_path, query):
            keys = record.keys()

            def value(column, keys=keys, record=record):
                return record[column] if column and column in keys else ''

            additional = ', '.join(f'{name}={value(name)}' for name in extras)
            data_list.append((
                _timestamp(record['Timestamp']),
                record['Latitude'],
                record['Longitude'],
                radio,
                value('MCC'),
                value('MNC'),
                value(area),
                value(cell),
                value(channel),
                value(physical),
                additional,
                record['HorizontalAccuracy'],
                record['Altitude'],
                record['VerticalAccuracy'],
                record['Speed'],
                record['Course'],
                record['Confidence'],
            ))

    # A blanked timestamp is '' while the others are datetimes, so sort on a
    # number rather than comparing the two kinds.
    data_list.sort(key=lambda row: (not row[0], row[0].timestamp() if row[0] else 0))
    return data_headers, data_list, source_path


@artifact_processor
def locationdWifiTiles(context):
    source_path = get_file_path(context.get_files_found(), 'cache_encryptedB.db')
    data_list = []
    data_headers = (
        ('Access Timestamp', 'datetime'), ('Generation Timestamp', 'datetime'),
        'Southwest Latitude', 'Southwest Longitude', 'Delta Latitude', 'Delta Longitude',
        'Tile X', 'Tile Y',
        'Altitude', 'Minimum Altitude', 'Maximum Altitude', 'Index Entries', 'Input Points',
        'Expiration Age', 'Version', 'Flags')
    if not source_path:
        return data_headers, data_list, ''
    if not does_table_exist_in_db(source_path, 'WifiTileHeader'):
        return data_headers, data_list, source_path

    query = '''
    SELECT AccessTimestamp, GenerationTimestamp, SouthwestLatitude, SouthwestLongitude,
           DeltaLatitude, DeltaLongitude, TileX, TileY, Altitude, MinimumAltitude,
           MaximumAltitude, NumberOfIndexEntries, NumberOfInputPoints, ExpirationAge,
           Version, Flags
    FROM WifiTileHeader
    ORDER BY AccessTimestamp, WifiTileHeader.rowid
    '''

    for record in get_sqlite_db_records(source_path, query):
        data_list.append((
            _timestamp(record['AccessTimestamp']),
            _timestamp(record['GenerationTimestamp']),
            record['SouthwestLatitude'],
            record['SouthwestLongitude'],
            record['DeltaLatitude'],
            record['DeltaLongitude'],
            record['TileX'],
            record['TileY'],
            record['Altitude'],
            record['MinimumAltitude'],
            record['MaximumAltitude'],
            record['NumberOfIndexEntries'],
            record['NumberOfInputPoints'],
            record['ExpirationAge'],
            record['Version'],
            record['Flags'],
        ))

    return data_headers, data_list, source_path
