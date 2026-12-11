__artifacts_v2__ = {
    "chatgptConversationsMetadata": {
        "name": "ChatGPT - Conversations Metadata",
        "description": "Metadata from ChatGPT conversation files. Returned rows on ChatGPT "
                       "1.2023.159, 1.2023.347, 1.2024.219, 1.2024.233, 1.2026.013 and 1.2026.267 on the "
                       "tested images. 1.2025.261 (dexter_ios18) was run and held no "
                       "conversation files; other versions were not tested.",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-14",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Conversation files are read from four folders under Library/Application "
                 "Support in the app container: conversations-<id> (ChatGPT 1.2023.347 to "
                 "1.2024.233 on the tested images), conversations-v3-<id> (1.2026.013), "
                 "workspace-data/<user folder>/conversations-v3 (1.2026.267) and "
                 "conversations (1.2023.159). In workspace-data the conversations-v3 folder holds "
                 "a history/ folder of small files (85 to 106 bytes on hill_iphone15pro_ios26) that "
                 "hold an id and a state object. They carry no message tree and are not read; what "
                 "the state records is not documented here. Any app could use a folder named conversations, so "
                 "that folder is read only from a container that also holds "
                 "Library/Preferences/com.openai.chat.plist or com.openai.chat.StatsigService.plist. "
                 "Model, Default Model and Last Model are the configuration keys model, "
                 "default_model and last_model as stored. Which of them a file carries varied by "
                 "app version and between files of one image, each is blank where the file does "
                 "not store it, and what "
                 "distinguishes them is not documented here. Custom Instructions (Model) and "
                 "Custom Instructions (User) are blank on every row of every tested image: the "
                 "file stores an empty string on 17 files (adams_iphone12mini 10, "
                 "hexordia_ios1651 1, otto_ios17 1, hill_iphone15pro_ios26 5) and does not carry "
                 "the key on the other 44. "
                 "Custom Instructions (Enabled) and Is Temporary are blank where the file "
                 "does not store the key, and Is Temporary held False on every row that stored it. "
                 "Other configuration keys, such as gizmo_id and customizations on 1.2024.219, "
                 "are not reported. On adams_iphone12mini (all 10 files) and hill_iphone15pro_ios26 "
                 "(all 5) the custom instructions object also carries name_user_message, "
                 "other_user_message, role_user_message and traits_model_message, and on 4 of the "
                 "5 hill files personality_type_selection; all held empty strings and none is "
                 "reported. On hill_iphone15pro_ios26 (1.2026.267) Default Model held auto on all 5 "
                 "rows, Last Model is filled on 1 and Model on none. dexter_ios18 and falken_ios26 "
                 "hold the ChatGPT app container but no conversation files.",
        "paths": ('**/Containers/Data/Application/*/Library/Application Support/conversations-*/*.json',
                  '**/Containers/Data/Application/*/Library/Application Support/workspace-data/*/conversations-*/*.json',
                  '**/Containers/Data/Application/*/Library/Application Support/conversations/*.json',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.plist',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.StatsigService.plist'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | ChatGPT 1.2026.267 | 5 rows",
            "abe_ios16": "iOS 16.5 | ChatGPT 1.2023.159 | 5 rows",
            "adams_iphone12mini": "iOS 17.1.1 | ChatGPT 1.2026.013 | 10 rows",
            "dexter_ios18": "iOS 18.3.2 | ChatGPT 1.2025.261 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | ChatGPT 1.2026.013 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | ChatGPT 1.2024.233 | 16 rows",
            "hexordia_ios1651": "iOS 16.5.1 | ChatGPT 1.2023.347 | 3 rows",
            "otto_ios17": "iOS 17.5.1 | ChatGPT 1.2024.219 | 22 rows",
        }
    },
    "chatgptConversations": {
        "name": "ChatGPT - Conversations",
        "description": "Messages stored in ChatGPT conversation files, one row per "
                       "entry of the file's message tree, with the author role as "
                       "stored. Returned rows on ChatGPT "
                       "1.2023.159, 1.2023.347, 1.2024.219, 1.2024.233, 1.2026.013 and 1.2026.267 on the "
                       "tested images. 1.2025.261 (dexter_ios18) was run and held no "
                       "conversation files; other versions were not tested.",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-14",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "One row per node of the conversation's message tree, read from the same "
                 "folders and with the same container check as ChatGPT - Conversations Metadata. "
                 "Older files store the tree as a dictionary and Message ID is the dictionary key. "
                 "On felix_ios17 (9 of 150 rows) and otto_ios17 (27 of 172) that key differs from "
                 "the node's own id field, which is not reported. conversations-v3 files store a "
                 "list alternating the message id and its node; both layouts are read. Creation "
                 "Time is the message's create_time, read as Unix seconds and shown to the whole "
                 "second; the stored fraction is dropped. The Unix reading is not sourced from app "
                 "documentation; it places every value between 2022 and 2026 on the tested "
                 "images. Rows with no create_time are kept with a "
                 "blank Creation Time: 46 of 179 on adams_iphone12mini (25 tool, 19 system, 2 "
                 "assistant), 20 of 172 on otto_ios17, 8 of 150 on felix_ios17 and 2 of 17 on "
                 "hexordia_ios1651, those three all system entries. Node Created At is the node's "
                 "created_at, read as seconds since 2001-01-01 UTC and shown to the whole second; "
                 "the stored fraction is dropped. That reading is not sourced from app "
                 "documentation. It is used because it puts created_at within one second of "
                 "create_time on 456 of the 463 rows that store both on the five older images with rows. "
                 "created_at was present on "
                 "every row of those five images, including the 76 with no create_time. "
                 "On those 463 rows that have both, the two shown values are equal on 449 and differ "
                 "by 1 to 9 seconds on 12; on 7 of those 12 the stored values are less than one "
                 "second apart, and on one otto_ios17 row Node Created At is the earlier of the "
                 "two. On 2 rows Node Created At is later by about 20 minutes (otto_ios17) and by "
                 "about two days (hexordia_ios1651). "
                 "Creation Time and Node Created At are identical on all 21 rows of abe_ios16. What "
                 "created_at records is not documented here, so it is reported as its own column. "
                 "Content is the message's content.parts. Parts are joined with a newline, and a "
                 "part can hold line breaks of its own. Every message on the five older images "
                 "stored one part. On hill_iphone15pro_ios26 3 multimodal_text rows store two "
                 "parts, the asset pointer and a text string (empty on 1), and Content shows both "
                 "joined by a newline. Where a message has no "
                 "parts, Content shows its text key, or failing that its model_set_context key. "
                 "On the tested images code messages and the system_error messages of "
                 "adams_iphone12mini store text, and model_editable_context messages store "
                 "model_set_context (code: 7 rows on felix_ios17, 3 on adams_iphone12mini and 7 on "
                 "hill_iphone15pro_ios26; "
                 "system_error: 2 on adams_iphone12mini; model_set_context: 10 on otto_ios17, and "
                 "an empty string on the 11 of adams_iphone12mini). The code language and the "
                 "system_error name are not reported. Content is blank where every part is an "
                 "empty string (9 rows on "
                 "abe_ios16, 32 on felix_ios17, 5 on hexordia_ios1651, 32 on adams_iphone12mini, 42 "
                 "on otto_ios17) and on the 9 tether_quote, 3 tether_browsing_display and 3 "
                 "system_error rows of felix_ios17, whose content stores only its content_type. "
                 "Content Type is the message content's content_type, and held text on all 21 "
                 "rows of abe_ios16. Finish Details is the type key of metadata.finish_details. "
                 "Voice Mode "
                 "Message is the metadata key voice_mode_message as stored. It was stored only on "
                 "otto_ios17, True on 12 of 172 rows, and is blank where the key is absent: "
                 "Voice Mode Message has no value on any row of the other five images. "
                 "Metadata is the message's metadata object written as JSON, and blank where the "
                 "message stores no metadata key (6 rows on abe_ios16, 18 on felix_ios17, 4 on "
                 "hexordia_ios1651, 34 on otto_ios17). Media: "
                 "rows whose Content Type is multimodal_text (30 on adams_iphone12mini, 7 on "
                 "felix_ios17, 8 on hill_iphone15pro_ios26) carry an asset pointer, reported in "
                 "Content as the stored part written as JSON. The pointer is an app scheme and an "
                 "id, and the parts hold no file path. Attachment shows the image the app's image "
                 "cache holds for the pointer: Library/Caches/com.onevcat.Kingfisher.ImageCache.default "
                 "in the same container, which Kingfisher names with the SHA-256 of its cache key "
                 "(Sources/Cache/DiskStorage.swift line 391, Kingfisher ac5e07b2). That the key is "
                 "the pointer string was measured, not sourced: on hill_iphone15pro_ios26 3 of the "
                 "8 pointers have such a file, each file's size equals the part's stored size_bytes, "
                 "and those 3 are attached; the other 5 have none. adams_iphone12mini uses the same "
                 "pointer scheme and its cache holds 3 files, none named for any of its 25 "
                 "distinct pointers. felix_ios17 uses another scheme and holds no such cache. "
                 "Only a file starting with a JPEG, PNG or GIF signature is attached. Attachment "
                 "is blank on every row of the other tested images."
                 " On hill_iphone15pro_ios26 (1.2026.267): 4 of 83 rows, all system, have no "
                 "create_time, and created_at is present on all 83. Of the 79 rows that store both, "
                 "the stored values are less than one second apart on 69, the shown values are "
                 "equal on 54, and the largest difference between the shown values is 24 seconds on "
                 "one row, where Node Created At is the earlier. Content is "
                 "blank on 50 rows: 38 text rows (30 system, 4 assistant, 4 tool) whose parts are "
                 "empty strings, 7 model_editable_context rows whose model_set_context is an empty "
                 "string, 1 developer_content row that stores only its content_type, and 2 thoughts "
                 "and 2 reasoning_recap rows, which keep their text under thoughts and content keys "
                 "that are not read. Metadata is blank on 3 rows. "
                 "The conversation view groups rows by Conversation ID and treats Author user as "
                 "the sent side; Author is the role the file stores (user, assistant, system, tool), "
                 "and which device or account wrote a user entry is not recorded here.",
        "paths": ('**/Containers/Data/Application/*/Library/Application Support/conversations-*/*.json',
                  '**/Containers/Data/Application/*/Library/Application Support/workspace-data/*/conversations-*/*.json',
                  '**/Containers/Data/Application/*/Library/Application Support/conversations/*.json',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.plist',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.StatsigService.plist',
                  '**/Containers/Data/Application/*/Library/Caches/com.onevcat.Kingfisher.ImageCache.default/*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | ChatGPT 1.2026.267 | 83 rows",
            "abe_ios16": "iOS 16.5 | ChatGPT 1.2023.159 | 21 rows",
            "adams_iphone12mini": "iOS 17.1.1 | ChatGPT 1.2026.013 | 179 rows",
            "dexter_ios18": "iOS 18.3.2 | ChatGPT 1.2025.261 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | ChatGPT 1.2026.013 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | ChatGPT 1.2024.233 | 150 rows",
            "hexordia_ios1651": "iOS 16.5.1 | ChatGPT 1.2023.347 | 17 rows",
            "otto_ios17": "iOS 17.5.1 | ChatGPT 1.2024.219 | 172 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "conversationLabelColumn": "Conversation Title",
                "textColumn": "Content",
                "mediaColumn": "Attachment",
                "directionColumn": "Author",
                "directionSentValue": "user",
                "timeColumn": "Creation Time",
                "senderColumn": "Author",
            }
        },
    },
    "chatgptDraftConversations": {
        "name": "ChatGPT - Draft Conversations",
        "description": "Text held in the ChatGPT drafts-* JSON files, with the conversation id "
                       "stored beside it. No tested image is recorded as returning rows.",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-14",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "",
        "paths": ('**/Containers/Data/Application/*/Library/Application Support/drafts-*/*.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "pencil-minus"
    },
    "chatgptPreferences": {
        "name": "ChatGPT - Preferences",
        "description": "ChatGPT preferences (account information).",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-14",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "",
        "paths": ('**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.StatsigService.plist',
                  '**/Containers/Data/Application/*/Library/Preferences/com.segment.storage.oai.plist'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | ChatGPT 1.2026.267 | 2 rows",
            "dexter_ios18": "iOS 18.3.2 | ChatGPT 1.2025.261 | 2 rows",
            "felix_ios17": "iOS 17.6.1 | ChatGPT 1.2024.233 | 2 rows",
            "otto_ios17": "iOS 17.5.1 | ChatGPT 1.2024.219 | 2 rows",
        }
    },
    "chatgptMediaUploads": {
        "name": "ChatGPT - Media Uploads",
        "description": ".png files matched under the tmp directory of the ChatGPT app container, "
                       "when com.openai.chat.plist or com.openai.chat.StatsigService.plist "
                       "identifies that container",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-14",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "The tmp patterns match every app container. A container is taken as ChatGPT's "
                 "only when Library/Preferences/com.openai.chat.plist or "
                 "com.openai.chat.StatsigService.plist sits in it, and rows come only from that "
                 "container. With neither file, nothing is reported. In sample_data the five "
                 "images that hold ChatGPT have no .png in its tmp folder and returned 0 rows, so "
                 "no row has been produced from a real image; the row path is exercised by a "
                 "unit test on constructed paths and by a run over a hand-built folder, not by "
                 "any corpus image. Only .png files are reported. A row is not "
                 "evidence that a file was uploaded to ChatGPT.",
        "paths": ('**/Containers/Data/Application/*/tmp/photo-*.png',
                  '**/Containers/Data/Application/*/tmp/*/*.png',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.plist',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.StatsigService.plist'),
        "output_types": ["html","lava","tsv"],
        "artifact_icon": "photo",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | ChatGPT 1.2026.267 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | ChatGPT 1.2025.261 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | ChatGPT 1.2024.233 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | no ChatGPT preference file | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | no ChatGPT preference file | 0 rows",
            "iphone11_ios17": "iOS 17.3 | no ChatGPT preference file | 0 rows",
            "otto_ios17": "iOS 17.5.1 | ChatGPT 1.2024.219 | 0 rows",
            "abe_ios16": "iOS 16.5 | ChatGPT 1.2023.159 | 0 rows",
            "felix23_ios16": "iOS 16.5 | no ChatGPT preference file | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | no ChatGPT preference file | 0 rows",
        }
    },
    "chatgptVoicePrompts": {
        "name": "ChatGPT - Voice Prompts",
        "description": ".m4a files matched under the tmp directory of the ChatGPT app container, "
                       "when com.openai.chat.plist or com.openai.chat.StatsigService.plist "
                       "identifies that container",
        "author": "Evangelos Dragonas (@theAtropos4n6)",
        "creation_date": "2024-07-14",
        "last_update_date": "2026-11-27",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "The tmp patterns match every app container. A container is taken as ChatGPT's "
                 "only when Library/Preferences/com.openai.chat.plist or "
                 "com.openai.chat.StatsigService.plist sits in it, and rows come only from that "
                 "container. With neither file, nothing is reported. In sample_data the five "
                 "images that hold ChatGPT have no .m4a in its tmp folder and returned 0 rows, so "
                 "no row has been produced from a real image; the row path is exercised by a "
                 "unit test on constructed paths and by a run over a hand-built folder, not by "
                 "any corpus image. A row is an .m4a file under the ChatGPT tmp "
                 "folder and is not shown to be a voice prompt.",
        "paths": ('**/Containers/Data/Application/*/tmp/recordings/*.m4a',
                  '**/Containers/Data/Application/*/tmp/*/*.m4a',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.plist',
                  '**/Containers/Data/Application/*/Library/Preferences/com.openai.chat.StatsigService.plist'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "microphone",
        "sample_data": {
            "hill_iphone15pro_ios26": "iOS 26.3.1 | ChatGPT 1.2026.267 | 0 rows",
            "abe_ios16": "iOS 16.5 | ChatGPT 1.2023.159 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | ChatGPT 1.2025.261 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | ChatGPT 1.2024.233 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | no ChatGPT preference file | 0 rows",
            "otto_ios17": "iOS 17.5.1 | ChatGPT 1.2024.219 | 0 rows",
        }
    }
}

import hashlib
import json
import os
import re

import plistlib
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_ts_int_to_utc,
                               logfunc, webkit_timestampsconv)

_JSON_ERRORS = (json.JSONDecodeError, KeyError, ValueError, TypeError, AttributeError, OSError)
# plistlib.InvalidFileException is a ValueError; a malformed XML plist raises ExpatError.
_PLIST_ERRORS = (plistlib.InvalidFileException, ExpatError, OSError, ValueError, OverflowError)

_CONTAINER = re.compile(r'(?:^|[\\/])Containers[\\/]Data[\\/]Application[\\/]([^\\/]+)[\\/](.+)$')
# Preference files named for ChatGPT's bundle id. Only its own container holds them.
_MARKERS = ('Library/Preferences/com.openai.chat.plist',
            'Library/Preferences/com.openai.chat.StatsigService.plist')
# conversations-<id>/ and conversations-v3-<id>/ name the folder after ChatGPT's own ids.
# ChatGPT 1.2026.267 keeps conversations-v3/ inside workspace-data/<user folder>/, and that
# folder also holds a history/ folder of small state files that are not conversations. The 2023 app kept a plain
# conversations/ folder, a name any app could use, so that one is read only from a container a
# marker identifies.
_CONVERSATION_FILE = re.compile(
    r'^Library/Application Support/(?:workspace-data/[^/]+/)?conversations-[^/]+/[^/]+\.json$')
_LEGACY_CONVERSATION_FILE = re.compile(r'^Library/Application Support/conversations/[^/]+\.json$')


def _webkit(value):
    if not value:
        return ''
    try:
        return webkit_timestampsconv(int(value))
    except (ValueError, TypeError):
        return ''


def _unix(value):
    if not value:
        return ''
    try:
        return convert_ts_int_to_utc(int(value))
    except (ValueError, TypeError):
        return ''


def _as_json(value):
    """Text unchanged; objects and lists as JSON, the form the conversation file stores."""
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


# The text of a message is in parts for most content types. code and system_error keep it in
# text, and model_editable_context in model_set_context.
_TEXT_KEYS = ('parts', 'text', 'model_set_context')


def _message_text(body):
    if not isinstance(body, dict):
        return _as_json(body)
    for key in _TEXT_KEYS:
        if key in body:
            value = body[key]
            if isinstance(value, list):
                return '\n'.join(_as_json(part) for part in value)
            return _as_json(value)
    return ''


def _container_path(context, file_found):
    """Split a found file into (app container directory name, path inside that container).

    Works on the evidence-relative path, so the folder the report was written to is never
    read as part of the evidence.
    """
    match = _CONTAINER.search(context.get_relative_path(str(file_found)) or '')
    if not match:
        return '', ''
    return match.group(1), match.group(2).replace('\\', '/')


def _chatgpt_containers(context):
    """Return the app containers that hold a com.openai.chat preference file."""
    containers = set()
    for file_found in context.get_files_found():
        container, inner = _container_path(context, file_found)
        if inner in _MARKERS:
            containers.add(container)
    return containers


def _conversation_files(context):
    """Return the conversation JSON files, each once, the legacy folder only from ChatGPT's container."""
    containers = None
    files = []
    for file_found in dict.fromkeys(str(found) for found in context.get_files_found()):
        container, inner = _container_path(context, file_found)
        if _CONVERSATION_FILE.match(inner):
            files.append(file_found)
        elif _LEGACY_CONVERSATION_FILE.match(inner):
            if containers is None:
                containers = _chatgpt_containers(context)
            if container in containers:
                files.append(file_found)
    return files


def _tree_nodes(storage):
    """Yield (message id, node) from a conversation tree.

    Older files keep the nodes in a dict keyed by message id. conversations-v3 files keep a
    list alternating the message id and its node.
    """
    if isinstance(storage, dict):
        yield from storage.items()
    elif isinstance(storage, list):
        for index, node in enumerate(storage):
            if isinstance(node, dict):
                previous = storage[index - 1] if index else None
                yield (previous if isinstance(previous, str) else node.get('id', '')), node


@artifact_processor
def chatgptConversationsMetadata(context):
    data_headers = (
        ('Creation Time', 'datetime'), ('Modification Date', 'datetime'), 'Title', 'Conversation ID',
        'Model', 'Default Model', 'Last Model', 'Custom Instructions (Model)',
        'Custom Instructions (User)', 'Custom Instructions (Enabled)', 'Is Temporary', 'File Path')
    data_list = []
    sources = []

    for file_found in _conversation_files(context):
        try:
            with open(file_found, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
            config = data.get('configuration', {})
            ci = config.get('custom_instructions', {})
            data_list.append((
                _webkit(data.get('creation_date', 0)), _webkit(data.get('modification_date', 0)),
                data.get('title', ''), data.get('id', ''), config.get('model', ''),
                config.get('default_model', ''), config.get('last_model', ''),
                ci.get('about_model_message', ''), ci.get('about_user_message', ''),
                ci.get('active', ''), config.get('is_temporary_chat', ''),
                context.get_relative_path(file_found)))
            sources.append(context.get_relative_path(file_found))
        except _JSON_ERRORS:
            logfunc(f'Error parsing ChatGPT conversation metadata from -> {file_found}')

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


_IMAGE_CACHE = 'Library/Caches/com.onevcat.Kingfisher.ImageCache.default/'
_IMAGE_SIGNATURES = (b'\xff\xd8\xff', b'\x89PNG\r\n\x1a\n', b'GIF87a', b'GIF89a')


def _image_cache(context):
    """{(container, file name without extension): path} for the image cache of ChatGPT's containers.

    The folder is named for the image library, not for the app, so only a container that a
    ChatGPT preference file identifies is indexed.
    """
    containers = _chatgpt_containers(context)
    entries = {}
    for file_found in dict.fromkeys(str(found) for found in context.get_files_found()):
        container, inner = _container_path(context, file_found)
        if container in containers and inner.startswith(_IMAGE_CACHE) and inner.count('/') == 3:
            entries.setdefault((container, os.path.basename(file_found).split('.', 1)[0]), file_found)
    return entries


def _attachment(images, container, body):
    """The cached image a message's asset pointer names, as a media reference, or ''.

    The image library names a cached file with the SHA-256 of its cache key. The key ChatGPT
    used for these files is the asset pointer string stored in the message part, which was
    measured, not sourced. Only a file starting with an image signature is attached.
    """
    if not isinstance(body, dict) or body.get('content_type') != 'multimodal_text':
        return ''
    for part in body.get('parts') or []:
        pointer = part.get('asset_pointer') if isinstance(part, dict) else None
        if not isinstance(pointer, str) or not pointer:
            continue
        path = images.get((container, hashlib.sha256(pointer.encode('utf-8')).hexdigest()))
        if not path:
            continue
        try:
            with open(path, 'rb') as handle:
                head = handle.read(16)
        except OSError as error:
            logfunc(f'ChatGPT: could not read {path}: {error}')
            continue
        if head.startswith(_IMAGE_SIGNATURES):
            return check_in_media(path, os.path.basename(path))
        logfunc(f'ChatGPT: cached file for an asset pointer is not an image: {path}')
    return ''


@artifact_processor
def chatgptConversations(context):
    # Ordered for the conversation view: time columns, then author (direction and sender),
    # conversation title, text and attachment, then the rest in their earlier order.
    data_headers = (
        ('Creation Time', 'datetime'), ('Node Created At', 'datetime'), 'Author',
        'Conversation Title', 'Content', ('Attachment', 'media'), 'Message ID', 'Conversation ID',
        'Content Type', 'Finish Details', 'Voice Mode Message', 'Metadata', 'File Path')
    data_list = []
    sources = []
    images = _image_cache(context)

    for file_found in _conversation_files(context):
        try:
            with open(file_found, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
        except _JSON_ERRORS:
            logfunc(f'Error parsing ChatGPT conversation from -> {file_found}')
            continue

        title = data.get('title', '')
        conv_id = data.get('id', '')
        tree = data.get('tree', {})
        storage = tree.get('storage', {}) if isinstance(tree, dict) else {}
        if not isinstance(storage, (dict, list)):
            logfunc(f'ChatGPT conversation tree not read, unrecognised layout -> {file_found}')
            continue
        rel = context.get_relative_path(file_found)
        container = _container_path(context, file_found)[0]
        for message_id, message_details in _tree_nodes(storage):
            content = message_details.get('content', {})
            author = content.get('author', {}).get('role', '')
            body = content.get('content', {})
            # Metadata stays blank when the message has no metadata key, so it is not
            # confused with a stored empty object.
            stored_metadata = content.get('metadata')
            metadata = stored_metadata if isinstance(stored_metadata, dict) else {}
            finish_details = metadata.get('finish_details')
            data_list.append((
                _unix(content.get('create_time')), _webkit(message_details.get('created_at')),
                author, title, _message_text(body), _attachment(images, container, body),
                message_id, conv_id,
                body.get('content_type', '') if isinstance(body, dict) else '',
                finish_details.get('type', '') if isinstance(finish_details, dict) else '',
                metadata.get('voice_mode_message', ''), _as_json(stored_metadata), rel))
        sources.append(rel)

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


@artifact_processor
def chatgptDraftConversations(context):
    data_headers = ('Conversation ID', 'Content', 'File Path')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not (file_found.endswith('.json') and 'drafts-' in file_found):
            continue
        try:
            with open(file_found, 'r', encoding='utf-8') as fh:
                data = json.load(fh)
            data_list.append((data.get('conversation_id', ''),
                              data.get('content', {}).get('text', ''),
                              context.get_relative_path(file_found)))
            sources.append(context.get_relative_path(file_found))
        except _JSON_ERRORS:
            logfunc(f'Error parsing ChatGPT draft messages from -> {file_found}')

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


@artifact_processor
def chatgptPreferences(context):
    data_headers = ('Account ID', 'User ID', 'Email', 'Plan Type', 'Paid Plan', 'Workspace ID',
                    'Device ID', 'Segments Events')
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        name = os.path.basename(file_found)

        if name.endswith('com.openai.chat.StatsigService.plist'):
            try:
                with open(file_found, 'rb') as fh:
                    plist_data = plistlib.load(fh)
            except _PLIST_ERRORS as ex:
                logfunc(f'Error parsing ChatGPT preferences from -> {file_found}: {ex}')
                continue
            data_list.append((plist_data.get('accountID', ''), plist_data.get('userID', ''),
                              plist_data.get('userEmail', ''), plist_data.get('planType', ''),
                              '', '', '', ''))
            sources.append(context.get_relative_path(file_found))

        elif name.endswith('com.segment.storage.oai.plist'):
            try:
                with open(file_found, 'rb') as fh:
                    plist_data = plistlib.load(fh)
            except _PLIST_ERRORS as ex:
                logfunc(f'Error parsing ChatGPT account from -> {file_found}: {ex}')
                continue
            traits = {}
            traits_raw = plist_data.get('segment.traits')
            if traits_raw:
                try:
                    traits = plistlib.loads(traits_raw)
                except (*_PLIST_ERRORS, TypeError) as ex:
                    logfunc(f'Error parsing ChatGPT nested plist from {file_found}: {ex}')
            data_list.append(('', plist_data.get('segment.userId', ''), '',
                              traits.get('plan_type', ''), traits.get('has_paid_plan', ''),
                              traits.get('workspace_id', ''), traits.get('device_id', ''),
                              plist_data.get('segment.events', '')))
            sources.append(context.get_relative_path(file_found))

    return data_headers, data_list, '\n'.join(dict.fromkeys(sources))


def _checkin_tmp_media(context, extension):
    """Check in tmp media of a given extension belonging to the ChatGPT app container.

    The tmp patterns match every app container. Without a preference file naming the
    ChatGPT container, the matched files are some other app's (#1732 reported
    Voice Memos recordings here), so nothing is reported.
    """
    containers = _chatgpt_containers(context)
    data_list = []
    source_dirs = set()
    if not containers:
        return data_list, ''
    # A file matched by two of the patterns is listed twice.
    for file_found in dict.fromkeys(str(found) for found in context.get_files_found()):
        container, inner = _container_path(context, file_found)
        if container not in containers:
            continue
        if not (inner.startswith('tmp/') and inner.endswith(extension)):
            continue
        media_ref = check_in_media(file_found, os.path.basename(file_found))
        source_dirs.add(os.path.dirname(file_found))
        data_list.append((media_ref, os.path.basename(file_found),
                          context.get_relative_path(file_found)))
    return data_list, '\n'.join(sorted(source_dirs))


@artifact_processor
def chatgptMediaUploads(context):
    data_headers = (('Media', 'media'), 'File Name', 'File Path')
    data_list, source_path = _checkin_tmp_media(context, '.png')
    return data_headers, data_list, source_path


@artifact_processor
def chatgptVoicePrompts(context):
    data_headers = (('Audio', 'media'), 'File Name', 'File Path')
    data_list, source_path = _checkin_tmp_media(context, '.m4a')
    return data_headers, data_list, source_path
