""" springboard """
__artifacts_v2__ = {
    "icons_screen": {
        "name": "iOS Home Screen Layout",
        "description": "Home screen layout: apps, web clips, folders, widgets, the dock and the Today "
                       "View, per screen page",
        "author": "@JamesHabben, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Parsed from SpringBoard/IconState.plist (keys iconLists, buttonBar and today). "
                 "Items are listed in the order the plist stores them; that this is the order on "
                 "screen was not checked against a device. Only the first IconState.plist found is "
                 "read, and the run log gives the count of any others. Type is assigned by this "
                 "module from the shape of the entry. A text entry is a Web Clip when its name is "
                 "that of a .webclip folder holding an Info.plist in the extraction, an App when it "
                 "holds a dot, and otherwise Other (as stored). Whether an App entry was installed "
                 "is not checked. The Name of a Widget is its widgetIdentifier, or its elementType "
                 "when that is not widget. A Stack lists the same for each element. Widget "
                 "Container Bundle ID is the stored containerBundleIdentifier, or bundleIdentifier when there "
                 "is none. That second case is from the code: every widget with a bundleIdentifier "
                 "on abe_ios16, dexter_ios18, hc_ios17_2, iphone11_ios17, magnet_ios16 and "
                 "otto_ios17 has both, and its bundleIdentifier starts with its "
                 "containerBundleIdentifier. The container is taken to be the app that holds the "
                 "widget; no source was found to confirm that. For a Stack the values follow the "
                 "order of Name, with 'none "
                 "stored' for an element that has neither. The last column holds the gridSize of a "
                 "Widget or Stack, and the number of entries listed for a Folder. Dock rows come "
                 "from the buttonBar key and Today View rows from the today key; those screen names "
                 "are this module's. An entry of any other shape is not reported, nor is an entry in a "
                 "folder that is not text, and the run log gives the count. The plist's "
                 "ignored key (1 or 2 text entries on all of those images but otto_ios17) is not "
                 "reported: its meaning is not established. See 'iOS Home Screen Layout - Visual' for a "
                 "rendered image of each screen.",
        "paths": ('**/SpringBoard/IconState.plist', '*/WebClips/*.webclip/Info.plist'),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "layout-grid",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 96 rows",
            "dexter_ios18": "iOS 18.3.2 | 113 rows",
            "felix_ios17": "iOS 17.6.1 | 75 rows",
            "fsfull002_ios17": "iOS 17.1 | 72 rows",
            "hc_ios18_7": "iOS 18.7.8 | 83 rows",
            "iphone11_ios17": "iOS 17.3 | 102 rows",
            "iphone12_ios18": "iOS 18.7 | 84 rows",
            "iphone14plus_ios18": "iOS 18.0 | 64 rows",
            "otto_ios17": "iOS 17.5.1 | 92 rows",
            "abe_ios16": "iOS 16.5 | 98 rows",
            "felix23_ios16": "iOS 16.5 | 67 rows",
            "hickman_ios13": "iOS 13.3.1 | 77 rows",
            "hickman_ios14": "iOS 14.3 | 90 rows",
            "jess_ios15": "iOS 15.0.2 | 54 rows",
            "magnet_ios16": "iOS 16.1.1 | 76 rows",
            "hc_ios17_2": "iOS 17.2.1 | 74 rows",
        }
    },
    "icons_screen_visual": {
        "name": "iOS Home Screen Layout - Visual",
        "description": "Diagram of each home screen page, the dock and the Today View, drawn by the tool",
        "author": "@JamesHabben, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "A PNG is rendered per screen page from SpringBoard/IconState.plist as a visual "
                 "reference. It is not a picture of the screen: items are laid out four to a row, at "
                 "most four items of a folder or stack are shown and long names are cut. The 'iOS Home "
                 "Screen Layout' artifact lists every entry this module reports and explains the "
                 "types. A page shown here as Screen N is Page N in that artifact.",
        "paths": ('**/SpringBoard/IconState.plist', '*/WebClips/*.webclip/Info.plist'),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "layout-grid",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 5 rows",
            "dexter_ios18": "iOS 18.3.2 | 5 rows",
            "felix_ios17": "iOS 17.6.1 | 5 rows",
            "fsfull002_ios17": "iOS 17.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | 5 rows",
            "iphone11_ios17": "iOS 17.3 | 7 rows",
            "iphone12_ios18": "iOS 18.7 | 5 rows",
            "iphone14plus_ios18": "iOS 18.0 | 5 rows",
            "otto_ios17": "iOS 17.5.1 | 5 rows",
            "abe_ios16": "iOS 16.5 | 6 rows",
            "felix23_ios16": "iOS 16.5 | 5 rows",
            "hickman_ios13": "iOS 13.3.1 | 4 rows",
            "hickman_ios14": "iOS 14.3 | 4 rows",
            "jess_ios15": "iOS 15.0.2 | 5 rows",
            "magnet_ios16": "iOS 16.1.1 | 5 rows",
            "hc_ios17_2": "iOS 17.2.1 | 5 rows",
        }
    },
    "springboard_wallpaper": {
        "name": "SpringBoard Wallpaper",
        "description": "Wallpaper and thumbnail files named *Background* under the SpringBoard folder",
        "author": "@JamesHabben, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Wallpaper files in the cpbitmap format are converted to PNG when possible. A "
                 "cpbitmap file is converted with the first row alignment (16, 8 or 4 pixels, tried in "
                 "an order set from the iOS version) whose pixel data is no larger than the file. The "
                 "Status column names the alignment used. The choice is not checked against the image. "
                 "Variant is derived by this module from the words lock, home, original, thumbnail and dark in the file name. A HEIC "
                 "file is converted to JPEG, or to PNG when it has transparency. When the decoder "
                 "refuses a file that is stored in parts (tiles), the parts that can be read are "
                 "shown, always as a JPEG, with grey stripes where parts are missing. The HTML "
                 "report gives the number of parts read and a link to the original below the "
                 "picture. Damage that the computer's decoder does not report is not marked, so a "
                 "picture without a mark can still be wrong. JPEG and PNG files are attached without conversion. When a "
                 "cpbitmap or HEIC file cannot be converted, the original file is attached if possible. "
                 "Status says whether it was attached. File Created and File Modified are the times the extraction gives for "
                 "the file, not read from the image. For a folder input they are the times of the "
                 "examiner's copy, and on macOS and Linux File Created is then the copy's inode change "
                 "time. A tar extraction gives no creation time, and File Created is blank.",
        "paths": (
            '**/SpringBoard/*Background*.cpbitmap',
            '**/SpringBoard/*Background*.jpg',
            '**/SpringBoard/*Background*.jpeg',
            '**/SpringBoard/*Background*.png',
            '**/SpringBoard/*Background*.heic',
        ),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "ctf2020_ios12": "iOS 12.4 | 3 rows",
            "fsfull002_ios17": "iOS 17.1 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 6 rows",
            "jess_ios15": "iOS 15.0.2 | 6 rows",
            "hc_ios17_2": "iOS 17.2.1 | 3 rows",
        }
    },
    "posterboard_wallpaper": {
        "name": "PosterBoard Wallpaper",
        "description": "Image files in folders named output.layerStack",
        "author": "@JamesHabben, Claude",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "HEIC, JPEG and PNG files in folders named output.layerStack are reported. The paths "
                 "match any folder of that name and do not check that it sits in a PosterBoard "
                 "container. Layer Image is named after that folder. Whether an image was ever set as "
                 "the wallpaper is not established: on iphone11_ios17, 248 of 250 rows sit under a tmp folder. "
                 "A HEIC layer is converted to JPEG, or to PNG when it has transparency. When the "
                 "decoder refuses a layer that is stored in parts (tiles), the parts that can be "
                 "read are shown, always as a JPEG, with grey stripes where parts are missing. "
                 "The HTML report gives the number of parts read and a link to the original below "
                 "the picture. Damage that the computer's decoder does not report is not marked, "
                 "so a picture without a mark can still be wrong. When a HEIC layer cannot be "
                 "converted, the original file is attached if possible. Status says whether it was "
                 "attached. Layer Name is made by this module "
                 "from the file name (extension removed, underscores and hyphens replaced by "
                 "spaces). File Created and File Modified are the times the extraction gives for the "
                 "file, not read from the image. For a folder input they are the times of the "
                 "examiner's copy, and on macOS and Linux File Created is then the copy's inode change "
                 "time. A tar extraction gives no creation time, and File Created is blank. File Created and "
                 "File Modified are equal to the second on every row of abe_ios16, "
                 "dexter_ios18, iphone11_ios17 and otto_ios17.",
        "paths": (
            '**/output.layerStack/*.[hH][eE][iI][cC]',
            '**/output.layerStack/*.[jJ][pP][gG]',
            '**/output.layerStack/*.[jJ][pP][eE][gG]',
            '**/output.layerStack/*.[pP][nN][gG]',
        ),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "iphone11_ios17": "iOS 17.3 | 250 rows",
            "abe_ios16": "iOS 16.5 | 11 rows",
            "dexter_ios18": "iOS 18.3.2 | 17 rows",
            "otto_ios17": "iOS 17.5.1 | 35 rows",
        },
    }
}

import hashlib
import io
import os
import plistlib
import shutil
import struct
import tempfile
from pathlib import Path

from packaging import version
from PIL import Image, ImageDraw, ImageFont

from scripts.context import Context

from scripts.ilapfuncs import (
    artifact_processor,
    check_in_embedded_media,
    check_in_media,
    convert_unix_ts_to_utc,
    heic_state,
    lava_get_full_media_info,
    logfunc
)
from scripts.filetype import get_signature_bytes, guess_mime

_COLS = 4
_CELL_W = 200
_CELL_H = 70
_PAD = 8
_HEADER = 34
_APP = 'App'
_WEB_CLIP = 'Web Clip'
_OTHER = 'Other (as stored)'
_KIND_COLORS = {_APP: '#2d4a7a', _WEB_CLIP: '#2d6f7a', _OTHER: '#555555',
                'Folder': '#7a5a2d', 'Widget': '#2d7a4a', 'Stack': '#5a2d7a'}
_CPBITMAP_EXT = '.cpbitmap'
_HEIC_EXT = '.heic'
_MAX_CPBITMAP_PIXELS = 50000000


def _font(size):
    for path in ('DejaVuSans.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                 '/System/Library/Fonts/Supplemental/Arial.ttf', '/Library/Fonts/Arial.ttf'):
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def _find_plist(context):
    matched = [str(file_found) for file_found in context.get_files_found()
               if str(file_found).endswith('IconState.plist')]
    if len(matched) > 1:
        logfunc(f'iOS Home Screen Layout: {len(matched) - 1} other IconState.plist file(s) '
                'not read; only the first one found is read')
    return matched[0] if matched else ''


def _load(context):
    source_path = _find_plist(context)
    if not source_path:
        return None, ''
    try:
        with open(source_path, 'rb') as fp:
            return plistlib.load(fp), context.get_relative_path(source_path)
    except (plistlib.InvalidFileException, ValueError, OSError) as ex:
        logfunc(f'Failed to read IconState.plist {source_path}: {ex}')
        return None, context.get_relative_path(source_path)


def _web_clip_names(context):
    """The names of the .webclip folders whose Info.plist was found."""
    return {folder[:-len('.webclip')] for folder in
            (_path_name(os.path.dirname(str(path))) for path in context.get_files_found())
            if folder.endswith('.webclip')}


def _text_kind(name, web_clips):
    if name in web_clips:
        return _WEB_CLIP
    return _APP if '.' in name else _OTHER


def _widget_name(widget):
    element_type = widget.get('elementType')
    return (widget.get('widgetIdentifier') if element_type == 'widget' else element_type) or ''


def _widget_container(widget):
    return widget.get('containerBundleIdentifier') or widget.get('bundleIdentifier') or ''


def _iter_items(entries, web_clips):
    """Normalize a page, the dock or the Today View into {kind, name, grid, app, contents} dicts.

    contents holds (kind, name) pairs for a folder and names for a stack. The number of
    entries that are not reported, those inside folders included, is returned with the items.
    """
    items = []
    skipped = 0
    for entry in entries:
        item = {'kind': '', 'name': '', 'grid': '', 'app': '', 'contents': []}
        if isinstance(entry, str):
            item.update(kind=_text_kind(entry, web_clips), name=entry)
        elif isinstance(entry, dict) and 'listType' in entry:
            members = [member for sub in entry.get('iconLists', []) for member in sub]
            contents = [(_text_kind(member, web_clips), member) for member in members
                        if isinstance(member, str)]
            skipped += len(members) - len(contents)
            item.update(kind='Folder', name=entry.get('displayName', ''), contents=contents)
        elif isinstance(entry, dict) and 'gridSize' in entry and 'elementType' in entry:
            item.update(kind='Widget', name=_widget_name(entry), grid=entry['gridSize'],
                        app=_widget_container(entry))
        elif isinstance(entry, dict) and 'gridSize' in entry and 'elements' in entry:
            elements = entry['elements']
            item.update(kind='Stack', name='Stack', grid=entry['gridSize'],
                        app=', '.join(_widget_container(w) or 'none stored' for w in elements),
                        contents=[_widget_name(w) for w in elements])
        else:
            skipped += 1
            continue
        items.append(item)
    return items, skipped


def _render_page(title, items):
    """Render a screen page (list of normalized items) to PNG bytes."""
    rows = max(1, (len(items) + _COLS - 1) // _COLS)
    width = _COLS * _CELL_W + _PAD
    height = _HEADER + rows * _CELL_H + _PAD
    img = Image.new('RGB', (width, height), '#1e1e1e')
    draw = ImageDraw.Draw(img)
    draw.text((_PAD, _PAD), title, fill='#ffffff', font=_font(16))

    for i, item in enumerate(items):
        cx = (i % _COLS) * _CELL_W + _PAD
        cy = _HEADER + (i // _COLS) * _CELL_H
        draw.rectangle([cx, cy, cx + _CELL_W - _PAD, cy + _CELL_H - _PAD],
                       fill=_KIND_COLORS[item['kind']], outline='#888888')
        if item['kind'] == _APP:
            header = item['name']
            subs = []
        elif item['kind'] in (_WEB_CLIP, _OTHER):
            header = f"[{item['kind']}]"
            subs = [item['name']]
        elif item['kind'] == 'Folder':
            header = f"[Folder] {item['name']}"
            subs = [name if kind == _APP else f'[{kind}] {name}' for kind, name in item['contents']]
        elif item['kind'] == 'Widget':
            header = f"[Widget] {item['grid']}".strip()
            subs = [item['name']]
        else:
            header = f"[Stack] {item['grid']}".strip()
            subs = item['contents']
        draw.text((cx + 4, cy + 4), header[:30], fill='#ffffff', font=_font(11))
        sy = cy + 22
        for sub in subs[:4]:
            draw.text((cx + 6, sy), str(sub)[:32], fill='#cfcfcf', font=_font(9))
            sy += 11

    buf = io.BytesIO()
    img.save(buf, format='PNG')
    return buf.getvalue()


def _path_name(path):
    return str(path).replace('\\', '/').rstrip('/').split('/')[-1]


def _springboard_variant(name):
    lowered = name.lower()
    variants = []
    if 'lock' in lowered:
        variants.append('Lock Screen')
    if 'home' in lowered:
        variants.append('Home Screen')
    if 'original' in lowered:
        variants.append('Original')
    if 'thumbnail' in lowered:
        variants.append('Thumbnail')
    if 'dark' in lowered:
        variants.append('Dark')
    return ', '.join(variants) if variants else 'Unspecified'


def _posterboard_layer_name(name):
    return Path(name).stem.replace('_', ' ').replace('-', ' ')


def _file_timestamps(context, file_found):
    file_info = context.get_seeker().file_infos.get(file_found)
    if not file_info:
        return '', ''

    return (
        # 0 is what the tar reader gives when the archive holds no creation time.
        convert_unix_ts_to_utc(file_info.creation_date) if file_info.creation_date else '',
        convert_unix_ts_to_utc(file_info.modification_date)
    )


def _cpbitmap_alignment_candidates(ios_version):
    if not ios_version:
        return (16, 8, 4)

    try:
        parsed_version = version.parse(ios_version)
    except version.InvalidVersion:
        return (16, 8, 4)

    if parsed_version < version.parse('10'):
        preferred = 4
    elif parsed_version < version.parse('12'):
        preferred = 8
    else:
        preferred = 16

    return (preferred,) + tuple(offset for offset in (16, 8, 4) if offset != preferred)


def _convert_cpbitmap_to_png(cpbitmap_path, png_path, ios_version=''):
    cpbitmap = Path(cpbitmap_path).read_bytes()
    if len(cpbitmap) < 20:
        raise ValueError('cpbitmap is too small to contain dimensions')

    width = struct.unpack_from('<i', cpbitmap, len(cpbitmap) - 20)[0]
    height = struct.unpack_from('<i', cpbitmap, len(cpbitmap) - 16)[0]
    if width <= 0 or height <= 0 or width * height > _MAX_CPBITMAP_PIXELS:
        raise ValueError(f'invalid cpbitmap dimensions: {width}x{height}')

    for alignment in _cpbitmap_alignment_candidates(ios_version):
        line_width = ((width + alignment - 1) // alignment) * alignment
        required_size = line_width * height * 4
        if required_size > len(cpbitmap):
            continue

        image = Image.frombytes('RGBA', (width, height), cpbitmap[:required_size],
                                'raw', 'BGRA', line_width * 4, 1)
        image.save(png_path, 'PNG')
        return alignment

    raise ValueError(f'cpbitmap data is too small for dimensions: {width}x{height}')


def _attach_heic(file_found, filename):
    """Check in a HEIC wallpaper. check_in_media converts it and keeps the original beside it.

    Returns the media reference, or None, and the row's status.
    """
    try:
        # The name says HEIC. A file too damaged for its type to be found is tried as one too.
        mimetype = guess_mime(get_signature_bytes(file_found)) or 'image/heic'
        media_ref = check_in_media(file_found, filename, force_type=mimetype)
    except OSError as ex:
        logfunc(f'Failed to check in wallpaper media {file_found}: {ex}')
        media_ref = None
    if not media_ref:
        return None, 'Found, but media check-in failed'
    media_item = lava_get_full_media_info(media_ref)
    state = heic_state(media_item)
    if state.get('readable') == 'none':
        return media_ref, 'HEIC could not be read, original attached'
    if not state:
        if mimetype == 'image/heic':
            return media_ref, 'HEIC conversion failed, original attached'
        return media_ref, 'Media checked in'
    damaged = ', damaged' if state.get('damaged') else ''
    return media_ref, f"Converted HEIC to {media_item['type'].rsplit('/')[-1].upper()}{damaged}"


def _attach_original(file_found, filename, kind, **forced):
    """Check in a wallpaper that could not be converted as its original file.

    The original is passed as the converted file too, so check_in_media attaches it as it is
    and does not try to decode a HEIC a second time.
    Returns the media reference, or None, and the row's status.
    """
    try:
        media_ref = check_in_media(file_found, filename, file_found, **forced)
    except OSError as ex:
        logfunc(f'Failed to check in wallpaper media {file_found}: {ex}')
        media_ref = None
    if media_ref:
        return media_ref, f'{kind} conversion failed, original attached'
    return None, f'Found, but {kind} conversion failed'


def _conversion_dir():
    """A scratch folder for images converted to PNG, removed when the artifact finishes.

    The converted file used to be written beside the staged evidence, inside the report's
    data folder, which holds the copy of the extraction the report presents as the source.
    That added a file to it for every image converted. The folder is made in the report's
    output folder, so check_in_media can still hard link from it on the same volume.
    """
    output_params = Context.get_output_params()
    base = getattr(output_params, 'output_folder_base', None)
    return tempfile.mkdtemp(prefix='_converting_', dir=base if base and os.path.isdir(base) else None)


def _converted_png_path(work_dir, file_found):
    """Where to write the PNG of one source file. The name is unique per source path:
    check_in_media may hard link to it, so a later file must never be saved over it."""
    digest = hashlib.sha1(str(file_found).encode('utf-8', 'surrogatepass')).hexdigest()
    return Path(work_dir) / f'{digest}.png'


@artifact_processor
def icons_screen(context):
    """ See artifact description """
    data_headers = ('Screen', 'Type', 'Name', 'Folder', 'Widget Container Bundle ID',
                    'Grid Size or Folder Count')
    data_list = []
    plist, source_path = _load(context)
    if not plist:
        return data_headers, data_list, source_path

    web_clips = _web_clip_names(context)
    screens = [(f'Page {index}', page) for index, page in enumerate(plist.get('iconLists', []))]
    screens.append(('Dock', plist.get('buttonBar', [])))
    screens.append(('Today View', plist.get('today', [])))
    unreported = 0
    for screen, entries in screens:
        items, skipped = _iter_items(entries, web_clips)
        unreported += skipped
        for item in items:
            if item['kind'] == 'Folder':
                data_list.append((screen, 'Folder', item['name'], '', '',
                                  f"{len(item['contents'])} items"))
                for kind, name in item['contents']:
                    data_list.append((screen, kind, name, item['name'], '', ''))
            else:
                name = ', '.join(item['contents']) if item['kind'] == 'Stack' else item['name']
                data_list.append((screen, item['kind'], name, '', item['app'], item['grid']))

    if unreported:
        logfunc(f'iOS Home Screen Layout: {unreported} entry(ies) not reported, being '
                'of a shape this artifact does not read')

    return data_headers, data_list, source_path


@artifact_processor
def icons_screen_visual(context):
    """ See artifact description """
    data_headers = ('Screen', ('Layout', 'media'))
    data_list = []
    plist, source_path = _load(context)
    if not plist:
        return data_headers, data_list, source_path

    web_clips = _web_clip_names(context)
    pages = list(enumerate(plist.get('iconLists', [])))
    for label, key in (('Dock', 'buttonBar'), ('Today View', 'today')):
        if plist.get(key):
            pages.append((label, plist[key]))

    for label, page in pages:
        title = f'Screen {label}' if isinstance(label, int) else label
        try:
            png = _render_page(title, _iter_items(page, web_clips)[0])
            media_ref = check_in_embedded_media(source_path, png, f'home_screen_{label}.png',
                                                force_type='image/png', force_extension='png')
        except (OSError, ValueError) as ex:
            logfunc(f'Failed to render home screen {label}: {ex}')
            media_ref = None
        data_list.append((title, media_ref))

    return data_headers, data_list, source_path


@artifact_processor
def springboard_wallpaper(context):
    """ See artifact description """
    data_headers = (
        ('File Created', 'datetime'),
        ('File Modified', 'datetime'),
        ('Wallpaper', 'media'),
        'Variant',
        'Filename',
        'Status',
        'Source Path',
    )
    data_list = []
    source_dirs = set()
    ios_version = context.get_installed_os_version()

    work_dir = _conversion_dir()
    try:
        for file_found in context.get_files_found():
            file_found = str(file_found)
            source_dirs.add(os.path.dirname(file_found))
            source_path = context.get_relative_path(file_found)
            filename = _path_name(file_found)
            suffix = Path(filename).suffix.lower()
            variant = _springboard_variant(filename)
            created_at, modified_at = _file_timestamps(context, file_found)
            media_ref = None

            if suffix == _CPBITMAP_EXT:
                png_path = _converted_png_path(work_dir, file_found)
                try:
                    alignment = _convert_cpbitmap_to_png(file_found, png_path, ios_version)
                    media_ref = check_in_media(file_found, filename, png_path,
                                               force_type='image/png', force_extension='png')
                    status = f'Converted cpbitmap to PNG (alignment {alignment})'
                except (OSError, ValueError) as ex:
                    logfunc(f'Failed to convert cpbitmap wallpaper {file_found}: {ex}')
                    # The type is given: a sniffer would read the first pixels as a signature.
                    media_ref, status = _attach_original(
                        file_found, filename, 'cpbitmap', force_type='application/octet-stream',
                        force_extension='cpbitmap')
            elif suffix == _HEIC_EXT:
                media_ref, status = _attach_heic(file_found, filename)
            else:
                try:
                    media_ref = check_in_media(file_found, filename)
                except OSError as ex:
                    logfunc(f'Failed to check in SpringBoard wallpaper media {file_found}: {ex}')
                status = 'Media checked in' if media_ref else 'Found, but media check-in failed'

            data_list.append((
                created_at,
                modified_at,
                media_ref,
                variant,
                filename,
                status,
                source_path,
            ))
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)

    return data_headers, data_list, '\n'.join(sorted(source_dirs))


@artifact_processor
def posterboard_wallpaper(context):
    """ See artifact description """
    data_headers = (
        ('File Created', 'datetime'),
        ('File Modified', 'datetime'),
        ('Layer Image', 'media'),
        'Layer Name',
        'Filename',
        'Status',
        'Source Path',
    )
    data_list = []
    source_dirs = set()

    for file_found in context.get_files_found():
        file_found = str(file_found)
        source_dirs.add(os.path.dirname(file_found))
        source_path = context.get_relative_path(file_found)
        filename = _path_name(file_found)
        suffix = Path(filename).suffix.lower()
        layer_name = _posterboard_layer_name(filename)
        created_at, modified_at = _file_timestamps(context, file_found)
        media_ref = None

        if suffix == _HEIC_EXT:
            media_ref, status = _attach_heic(file_found, filename)
        else:
            try:
                media_ref = check_in_media(file_found, filename)
            except OSError as ex:
                logfunc(f'Failed to check in PosterBoard wallpaper media {file_found}: {ex}')
            status = 'Media checked in' if media_ref else 'Found, but media check-in failed'

        data_list.append((
            created_at,
            modified_at,
            media_ref,
            layer_name,
            filename,
            status,
            source_path,
        ))

    return data_headers, data_list, '\n'.join(sorted(source_dirs))
