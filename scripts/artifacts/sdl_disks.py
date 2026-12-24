__artifacts_v2__ = {
    "sdl_disks": {
        "name": "Sysdiagnose - Disks",
        "description": "Filesystem lines from the disks.txt in a sysdiagnose, as stored",
        "author": "@Hexordia, Claude",
        "creation_date": "2024-01-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Sysdiagnose",
        "notes": (
            "The file is a table headed Filesystem, Size, Used, Avail, Capacity, iused, ifree, %iused "
            "and Mounted on. Values are as stored. They are a snapshot from when the sysdiagnose was "
            "taken, not from when the device was extracted, and the file holds no time. On the seven "
            "test images (ai16_ios26_sysdiag, felix23_ios16, hc_ios26_sysdiag, hickman_ios13, "
            "hickman_ios14, magnet_ios16, rodeo_ios17_sysdiag) the sysdiagnose name in Source File "
            "holds a date, time and UTC offset. An image with more than one sysdiagnose has a set of "
            "rows for each, so a filesystem can appear more than once. Capacity is a percentage used, "
            "not a size. The table has the layout of Apple's df, whose code computes that column as "
            "Used divided by Used plus Available, not Used divided by Size "
            "(https://github.com/apple-oss-distributions/file_cmds/blob/659a8a301e2acf0343f8b8673a154a2ca4d07084/df/df.c#L637-L670). "
            "In its UNIX 2003 mode the code rounds the result up to the next whole percent. The 78 "
            "rows of those images fit that, allowing for the rounding of the stored Used and "
            "Available values. A line that does not split into exactly nine whitespace-separated "
            "fields, for example one with a space in its mount point, is skipped and not logged. All "
            "78 data lines in the 8 disks.txt files of those images split into nine."
        ),
        "paths": (
            '*/disks.txt',
            '*/sysdiagnose_*.tar.gz', '*/*_sysdiagnose.tar.gz',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "server",
        "sample_data": {
            "ai16_ios26_sysdiag": "iOS 26.5.2 sysdiagnose | 10 rows",
            "hc_ios26_sysdiag": "iOS 26 sysdiagnose | 9 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 sysdiagnose | 12 rows",
            "felix23_ios16": "iOS 16.5 | 20 rows",
            "hickman_ios13": "iOS 13.3.1 | 6 rows",
            "hickman_ios14": "iOS 14.3 | 10 rows",
            "magnet_ios16": "iOS 16.1.1 | 11 rows",
        }
    }
}

import tarfile
import zlib

from scripts.ilapfuncs import artifact_processor, get_sysdiagnose_files, logfunc

_READ_ERRORS = (OSError, EOFError, tarfile.TarError, zlib.error)


def _is_pax_header(path):
    """True for an entry some extractors write for a tar's pax header, not for a file."""
    return any(part.startswith('PaxHeader') for part in path.replace(' >> ', '/').split('/'))


@artifact_processor
def sdl_disks(context):
    data_list = []
    sources = []
    for file_obj, source_path in get_sysdiagnose_files(
            context.get_files_found(), 'disks.txt', text_mode=False):
        rel = context.get_relative_path(source_path)
        if _is_pax_header(rel):
            continue
        try:
            lines = file_obj.read().decode('utf-8', errors='replace').splitlines()
        except _READ_ERRORS as ex:
            logfunc(f'Failed to read {rel}: {ex}')
            continue
        sources.append(source_path)
        for line in lines:
            fields = line.split()
            # A table headed 'Filesystem Size Used Avail Capacity iused ifree %iused
            # Mounted on'; every data line on test data split into these nine fields.
            if len(fields) != 9 or fields[0] == 'Filesystem':
                continue
            data_list.append(tuple(fields) + (rel,))
    # 'iused' and '%iused' would sanitize to the same LAVA column name, so the inode
    # columns are spelled out.
    data_headers = ('Filesystem', 'Size', 'Used', 'Available', 'Capacity', 'Inodes Used',
                    'Inodes Free', 'Percent Inodes Used', 'Mounted On', 'Source File')
    return data_headers, data_list, '\n'.join(sources)
