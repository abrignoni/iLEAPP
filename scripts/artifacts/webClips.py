__artifacts_v2__ = {
    "web_clips": {
        "name": "Web Clips",
        "description": "Parses the Title and URL of each Info.plist and the icon.png found in the "
                       ".webclip folders of the WebClips directory. A .webclip folder can also hold "
                       "other files (cookie, database and cache files on dexter_ios18). This "
                       "artifact does not parse those files.",
        "author": "@AlexisBrignoni",
        "creation_date": "2020-04-20",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per .webclip folder under WebClips. Title and URL are the Info.plist keys of "
                 "those names, as stored. Icon is the folder's icon.png. A folder with no Info.plist or "
                 "no icon.png still gets a row with those cells empty (from the code; not seen on "
                 "dexter_ios18). Web Clip Folder Name is the folder's name without its .webclip "
                 "extension. Other Info.plist keys are not reported (15 other keys per file on "
                 "dexter_ios18, including FullScreen, IsAppClip, ConfigurationIsManaged, "
                 "PlaceholderBundleIdentifier and TrustedClientBundleIdentifiers). No time is reported: "
                 "the artifact does not show when a web clip was added or used.",
        "paths": ('*WebClips/*.webclip/*',),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "bookmark",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | 2 rows",
        }
    }
}
import os

from scripts.ilapfuncs import (
    logfunc,
    artifact_processor,
    check_in_media,
    get_plist_file_content,
    )


@artifact_processor
def web_clips(context):
    files_found = context.get_files_found()
    webclip_data = {}
    data_list = []
    source_dirs = set()
    source_path = ''
    for path_val in files_found:
        # Extract the unique identifier
        pathstr = str(path_val).replace("\\", "/")
        if not source_path:
            source_path = pathstr
        try:
            unique_id = pathstr.split("/WebClips/")[1].split(".webclip/")[0]
            if unique_id.endswith('.webclip'):
                unique_id = unique_id[:-8]
        except IndexError:
            continue
        if unique_id != "" and unique_id not in webclip_data:
            source_dirs.add(os.path.dirname(pathstr))
            webclip_data[unique_id] = {
                "Info": "",
                "Icon_path": "",
                "Icon_data": "",
                "Title": "",
                "URL": "",
            }
        # Is this the path to the info.plist?
        if "Info.plist" in pathstr:
            webclip_data[unique_id]["Info"] = path_val

        # Is this the path to the icon?
        if "icon.png" in pathstr:
            webclip_data[unique_id]["Icon_path"] = path_val
    logfunc(f"Webclips found: {len(webclip_data)} ")

    for unique_id, data in webclip_data.items():
        # Info plist information
        # logfunc(str(data))
        title = ""
        url = ""
        icon_ref = ""
        if data["Info"]:
            info_plist = get_plist_file_content(data["Info"])
            if info_plist:
                title = info_plist.get("Title", "")
                url = info_plist.get("URL", "")
        if data["Icon_path"]:
            icon_ref = check_in_media(
                data["Icon_path"],
                f"{unique_id}_icon.png"
                )
        data_list.append((icon_ref, title, url, unique_id))
    data_headers = (
        ('Icon', 'media'),
        'Title',
        'URL',
        'Web Clip Folder Name',
    )
    return data_headers, data_list, '\n'.join(sorted(source_dirs))
