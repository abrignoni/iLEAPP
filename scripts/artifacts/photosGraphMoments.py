__artifacts_v2__ = {
    "photosGraphMoments": {
        "name": "Photos Graph Moment Locations (photosgraph.kgdb)",
        "description": "Places the Photos app's knowledge graph (photosgraph.kgdb) links a moment"
                       " (a group of photos) to: the time window, coordinates and photo count the"
                       " link records, the place's name and coordinates, the moment's identifier,"
                       " and the moment's located photos and videos captured inside that window.",
        "author": "Heather Charpentier, Claude",
        "creation_date": "2026-10-14",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": ("photosgraph.kgdb is a store of nodes, edges (links between two nodes) and named "
                 "attributes on either. Each row is an edge that has a lat attribute. Start and End are "
                 "its utcs and utce (Unix seconds, UTC). A value at or before 1970-01-01 is left blank: "
                 "one iphone12_ios18 row holds such values. Latitude, Longitude, Photo Count and Relevance"
                 " are its lat, lng, noa and relevance. Moment Identifier is the lclid of the node the "
                 "edge starts from. Address and its coordinates are the name, lat and lng of the node it "
                 "points to. The name is empty on 2 abe_ios16 rows and absent on the 3 hickman_ios14 rows."
                 " A moment can link to more than one place, one row each, so a Moment Identifier can "
                 "repeat. Column meanings come from the attribute names and from comparison with "
                 "Photos.sqlite, not from Apple documentation. Counts here were measured on 983 rows (883 "
                 "moments counted per image, 877 distinct) from the 20 images with rows in sample_data. "
                 "Latitude and Longitude equalled the average of the coordinates of the located photos in "
                 "the window on all 957 rows where the photo count agrees, so on a row with several photos"
                 " the point may not be where any one photo was taken. What Relevance measures is not "
                 "established. Photos in Window lists, in capture order, the ZDIRECTORY / ZFILENAME of the"
                 " moment's ZASSET rows whose ZDATECREATED falls inside the window and whose ZLATITUDE is "
                 "not -180, read here as no location (no source for that value was found). It includes "
                 "videos, and noa counts them too. This is a match on time: no column read here names "
                 "which photo belongs to which place. The list equalled noa on 957 rows, held more photos "
                 "on 22 and fewer on 1, and 3 rows (hickman_ios14) have no noa. When the counts differ or "
                 "noa is absent, the photos are listed but not attached, and Photo Check says so. When "
                 "they agree, Photo Media attaches a photo only when exactly one file exists at its stored"
                 " path inside the same Media folder as the Photos.sqlite being read (letter case is "
                 "ignored for Media/DCIM and must match for Media/PhotoData), and its size equals the "
                 "stored ZORIGINALFILESIZE; Photo Check names any other photo and why. No file hash is "
                 "compared, so this does not prove the file's content. Photos are searched for under "
                 "Media/DCIM and Media/PhotoData only. When the original of a photo stored under PhotoData"
                 " is not attached, Thumbnail (not the original) shows the JPG kept in "
                 "PhotoData/Thumbnails/V2 in the folder named by the same stored path, and Photo Check "
                 "says so. On 7 of the sample_data images, 645 photos stored under PhotoData are listed on"
                 " rows whose counts agree: 74 have the original, 570 a thumbnail, and 1 neither. A "
                 "thumbnail is usually smaller than the original, it is a still for a video, and it can "
                 "look different from the original file. On 6 of these images, 1,089 photos on those rows,"
                 " most of them under Media/DCIM, have both files and were compared as small grayscale "
                 "copies: 6 did not match. All 6 were among the 25 whose ZHASADJUSTMENTS or "
                 "ZADJUSTMENTSSTATE value in Photos.sqlite is not 0. No source for those columns is cited."
                 " A HEIC still is attached as a JPEG copy made for the report (PNG when it has "
                 "transparency); of a damaged one the parts that can be read are shown, with grey "
                 "stripes where parts are missing, and one that cannot be converted is attached "
                 "as it is. The HTML report gives the number of parts read and a link to the "
                 "original below the picture. Damage that the computer's decoder does not report "
                 "is not marked, so a picture without a mark can still be wrong. "
                 "The Photos columns are empty when Photos.sqlite is not in the extraction. The photos may"
                 " not have been taken on this device; a row does not establish that the device was at the"
                 " place. Not covered: edges without a lat (scenes, people, dates and others), the "
                 "tombstone tables, and the iOS 13 layout, which keeps each attribute in its own table "
                 "(hickman_ios13 holds 2 located edges and gives no rows). Reference: Cellebrite, 'Was it "
                 "actually there? Locations Cheat Sheet' (May 2026), Media: photosgraph.kgdb."),
        "paths": ('*/PhotoData/Caches/GraphService/PhotosGraph/photosgraph.kgdb*',
                  '*/mobile/Media/PhotoData/Photos.sqlite*',
                  '*/mobile/Media/DCIM/*/*'),
        "output_types": ["html", "tsv", "lava", "kml", "timeline"],
        "artifact_icon": "photo",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 309 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 3 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "dexter_ios18": "iOS 18.3.2 | 189 rows",
            "falken_ios26": "iOS 26.2.1 | 2 rows",
            "felix23_ios16": "iOS 16.5 | 9 rows",
            "felix_ios17": "iOS 17.6.1 | 11 rows",
            "fsfull002_ios17": "iOS 17.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 9 rows",
            "hc_ios18_7": "iOS 18.7.8 | 6 rows",
            "hc_ios26": "iOS 26.5.2 | 6 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 10 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 3 rows",
            "hickman_ios15": "iOS 15.3.1 | 12 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 55 rows",
            "iphone11_ios17": "iOS 17.3 | 78 rows",
            "iphone12_ios18": "iOS 18.7 | 2 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 1 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 10 rows",
            "otto_ios17": "iOS 17.5.1 | 195 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 70 rows",
        }
    }
}

import glob
import os
from datetime import datetime, timezone

from scripts.ilapfuncs import (artifact_processor, check_in_media,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns, open_sqlite_db_readonly)


def _attach(path, name):
    """Register one photo / video file as media. check_in_media attaches a HEIC still as a
    JPEG copy the report can show; the original stays in the extraction."""
    return check_in_media(path, name)


def _norm(path):
    return str(path).replace('\\', '/').lower()


def _media_root(photos_db):
    """The Media folder the Photos.sqlite being read belongs to (.../Media/PhotoData/Photos.sqlite)."""
    norm = _norm(photos_db)
    i = norm.rfind('/photodata/photos.sqlite')
    return norm[:i] if i >= 0 else None


def _under_photodata(relative):
    return relative.lower().startswith('photodata/')


def _staged(seeker, media_path):
    """The files at one path under mobile/Media, staged by a search for that path alone. The
    PhotoData folders hold the whole library, so they are not in the artifact's paths."""
    return [str(p) for p in seeker.search('*/mobile/Media/' + media_path) if os.path.isfile(p)]


def _thumbnails(seeker, media_root, relative):
    """The JPG files Photos keeps in Thumbnails/V2 in the folder named by the photo's own stored
    ZDIRECTORY / ZFILENAME, in the same Media folder as the Photos.sqlite being read."""
    folder = f'PhotoData/Thumbnails/V2/{relative}'
    want = f'{media_root}/{folder.lower()}'
    return sorted(p for p in _staged(seeker, glob.escape(folder) + '/*.JPG')
                  if _norm(os.path.dirname(p)) == want)


def _resolve(media_root, found, relative, stored_size):
    """(path, reason) for one photo. The file must be the one at the stored ZDIRECTORY /
    ZFILENAME inside the same Media folder as the Photos.sqlite being read, exactly one such
    file, and its size must equal the stored ZORIGINALFILESIZE; otherwise no path and why."""
    if not media_root:
        return None, 'no Photos.sqlite location'
    want = f'{media_root}/{relative.lower()}'
    hits = [p for p in found if _norm(p) == want]
    if not hits:
        if _under_photodata(relative):
            return None, 'no file could be read at that path'
        if not relative.lower().startswith('dcim/'):
            return None, 'not searched for: outside Media/DCIM and Media/PhotoData'
        return None, 'no file found at that path under Media/DCIM'
    if len(hits) > 1:
        return None, 'more than one file at that path'
    if stored_size is None:
        return None, 'no stored size to compare'
    try:
        size = os.path.getsize(hits[0])
    except OSError:
        return None, 'file could not be read'
    if size != stored_size:
        return None, 'size differs from Photos.sqlite'
    return hits[0], None


NO_LOCATION = -180          # ZASSET.ZLATITUDE of a photo with no location
COCOA_EPOCH = 978307200     # ZDATECREATED is seconds since 2001-01-01 UTC


def _photos_by_moment(photos_db):
    """{ZMOMENT.ZUUID: [(ZDIRECTORY/ZFILENAME, ZORIGINALFILESIZE, capture time in Unix seconds,
    located), ...]} in capture order."""
    out = {}
    if not photos_db or not (does_table_exist_in_db(photos_db, 'ZASSET')
                             and does_table_exist_in_db(photos_db, 'ZMOMENT')):
        return out
    size_join = ('LEFT JOIN ZADDITIONALASSETATTRIBUTES ON ZADDITIONALASSETATTRIBUTES.ZASSET = ZASSET.Z_PK'
                 if does_table_exist_in_db(photos_db, 'ZADDITIONALASSETATTRIBUTES') else '')
    size_col = 'ZADDITIONALASSETATTRIBUTES.ZORIGINALFILESIZE' if size_join else 'NULL'
    rows = get_sqlite_db_records(photos_db, null_absent_columns(photos_db, f'''
        SELECT ZMOMENT.ZUUID, ZASSET.ZDIRECTORY, ZASSET.ZFILENAME, {size_col},
               ZASSET.ZDATECREATED, ZASSET.ZLATITUDE
        FROM ZASSET JOIN ZMOMENT ON ZMOMENT.Z_PK = ZASSET.ZMOMENT
        {size_join}
        ORDER BY ZASSET.ZDATECREATED, ZASSET.Z_PK
    '''))
    for uuid, directory, filename, size, created, latitude in rows:
        if uuid and filename:
            out.setdefault(uuid, []).append((
                f'{directory}/{filename}' if directory else filename, size,
                created + COCOA_EPOCH if created is not None else None,
                latitude is not None and latitude != NO_LOCATION))
    return out


def _in_window(entries, start, end):
    """The located photos captured inside the edge's utcs to utce window (both ends included)."""
    if start is None or end is None:
        return []
    return [e for e in entries if e[3] and e[2] is not None and start <= e[2] <= end]


def _unix_utc(value):
    """Unix seconds to UTC; None for a missing or non-positive value, and for one no date can hold."""
    if value is None:
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    try:
        return datetime.fromtimestamp(value, tz=timezone.utc) if value > 0 else None
    except (OverflowError, OSError, ValueError):
        logfunc(f'photosgraph.kgdb: a time was left blank because no date can hold it: {value}')
        return None


def _values(db, table, element_id, wanted):
    """{attribute name: value} for one node or edge, limited to the wanted attribute ids."""
    out = {}
    for attribute_id, int_value, real_value, string_value in db.execute(
            f'SELECT attributeId, intValue, realValue, stringValue FROM {table} WHERE elementId = ?',
            (element_id,)):
        name = wanted.get(attribute_id)
        if name is not None:
            out[name] = real_value if real_value is not None else \
                int_value if int_value is not None else string_value
    return out


@artifact_processor
def photosGraphMoments(context):
    data_headers = (('Start DateTime (utcs)', 'datetime'), ('End DateTime (utce)', 'datetime'),
                    'Latitude', 'Longitude', 'Photo Count (noa, as stored)', 'Address (as stored)',
                    'Address Latitude', 'Address Longitude', 'Moment Identifier (lclid)',
                    'Relevance (as stored)', 'Photos in Window (from Photos.sqlite)', 'Photo Check',
                    ('Photo Media', 'media'), ('Thumbnail (not the original)', 'media'))
    data_list = []
    found = [str(f) for f in context.get_files_found()]
    sources = [f for f in found if f.endswith('.kgdb')]
    photos_db = next((f for f in found if f.endswith('Photos.sqlite')), None)
    photos = _photos_by_moment(photos_db)
    media_root = _media_root(photos_db) if photos_db else None

    seeker = context.get_seeker()
    attached = {}               # one check-in (and HEIC conversion) per photo across rows

    def attach(relative, stored_size):
        """(media ref or None, thumbnail refs, why the photo was not attached) for one photo.
        An error on one photo is logged and named in the reason, so the other rows stay."""
        in_photodata = _under_photodata(relative)
        ref, thumbnails = None, []
        try:
            files = _staged(seeker, glob.escape(relative)) if in_photodata else found
            path, reason = _resolve(media_root, files, relative, stored_size)
            ref = _attach(path, relative) if path else None
            if not ref:
                reason = reason or 'could not be attached'
        except Exception as ex:  # pylint: disable=broad-exception-caught
            logfunc(f'Error reading a photo listed in photosgraph.kgdb: {type(ex).__name__}')
            reason = 'error while reading it'
        if ref or not in_photodata:
            return ref, thumbnails, reason
        note = '; no thumbnail could be read'
        try:
            files = _thumbnails(seeker, media_root, relative)
        except Exception as ex:  # pylint: disable=broad-exception-caught
            logfunc(f'Error reading a thumbnail of a photo listed in photosgraph.kgdb: {type(ex).__name__}')
            files, note = [], '; error while reading its thumbnail'
        for path in files:
            try:
                # named by the thumbnail's own path, so the copy keeps the .JPG extension
                thumbnail = _attach(path, f'Thumbnail of {relative}/{os.path.basename(path)}')
            except Exception as ex:  # pylint: disable=broad-exception-caught
                logfunc(f'Error reading a thumbnail of a photo listed in photosgraph.kgdb: {type(ex).__name__}')
                note = '; error while reading its thumbnail'
                continue
            if thumbnail:
                thumbnails.append(thumbnail)
        return ref, thumbnails, reason + ('; thumbnail shown' if thumbnails else note)

    def media(entries, noa):
        """(media refs or None, thumbnail refs or None, check text) for the photos listed on one row."""
        if not photos_db:
            return None, None, None
        if noa is None:
            return None, None, (f'located photos in the window: {len(entries)}, the graph records no count; '
                                'not attached')
        if len(entries) != noa:
            return None, None, (f'located photos in the window: {len(entries)}, the graph counts {noa}; '
                                'not attached because the counts differ')
        if not entries:
            return None, None, None
        refs, thumbnails, problems = [], [], []
        for relative, stored_size, _created, _located in entries:
            if relative not in attached:
                attached[relative] = attach(relative, stored_size)
            ref, thumbs, reason = attached[relative]
            if ref:
                refs.append(ref)
            else:
                thumbnails.extend(thumbs)
                problems.append(f'{relative} ({reason})')
        check = f'{len(refs)} of {len(entries)} attached by path and size'
        if problems:
            check += '; not attached: ' + ', '.join(problems)
        return refs or None, thumbnails or None, check

    edge_rows = []              # (edge values, moment values, place values, photos in the window)
    for source in sources:
        if not all(does_table_exist_in_db(source, t) for t in ('Attribute', 'Edge', 'EdgeValue', 'NodeValue')):
            continue
        db = open_sqlite_db_readonly(source)
        if not db:
            continue
        try:
            attributes = dict(db.execute('SELECT identifier, name FROM Attribute'))
            by_name = {name: identifier for identifier, name in attributes.items()}
            if 'lat' not in by_name or 'lng' not in by_name:
                continue
            edge_wanted = {by_name[n]: n for n in ('lat', 'lng', 'utcs', 'utce', 'noa', 'relevance') if n in by_name}
            node_wanted = {by_name[n]: n for n in ('lat', 'lng', 'name', 'lclid') if n in by_name}
            edges = db.execute('''
                SELECT Edge.identifier, Edge.sourceNodeId, Edge.targetNodeId
                FROM Edge JOIN EdgeValue ON EdgeValue.elementId = Edge.identifier
                WHERE EdgeValue.attributeId = ?
                ORDER BY Edge.identifier''', (by_name['lat'],)).fetchall()
            for edge_id, source_node, target_node in edges:
                edge = _values(db, 'EdgeValue', edge_id, edge_wanted)
                moment = _values(db, 'NodeValue', source_node, node_wanted)
                place = _values(db, 'NodeValue', target_node, node_wanted)
                edge_rows.append((edge, moment, place,
                                  _in_window(photos.get(moment.get('lclid'), []),
                                             edge.get('utcs'), edge.get('utce'))))
        except Exception as ex:  # pylint: disable=broad-exception-caught
            logfunc(f'Error reading photosgraph.kgdb moment locations: {ex}')
        finally:
            db.close()

    searched = {e[0] for edge, _moment, _place, entries in edge_rows if len(entries) == edge.get('noa')
                for e in entries if _under_photodata(e[0])}
    if searched:
        logfunc(f'Looking for {len(searched)} photos stored under PhotoData, one search for each')
    for edge, moment, place, entries in edge_rows:
        refs, thumbnails, check = media(entries, edge.get('noa'))
        data_list.append((_unix_utc(edge.get('utcs')), _unix_utc(edge.get('utce')),
                          edge.get('lat'), edge.get('lng'), edge.get('noa'),
                          place.get('name'), place.get('lat'), place.get('lng'),
                          moment.get('lclid'), edge.get('relevance'),
                          ', '.join(e[0] for e in entries) or None, check, refs, thumbnails))
    data_list.sort(key=lambda r: (r[0] is None, r[0] or datetime.min.replace(tzinfo=timezone.utc)))
    return data_headers, data_list, '\n'.join(sources + ([photos_db] if photos_db else []))
