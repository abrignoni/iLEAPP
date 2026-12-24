__artifacts_v2__ = {
    "keyboardInputContexts": {
        "name": "Keyboard Input Contexts",
        "description": ("Keyboard records from UITextInputContextIdentifiers.plist, both the copies in app "
                 "and app extension containers and the one under mobile/Library/Preferences: the input "
                 "context identifier, the keyboard language recorded against it and the recorded time. The identifier is "
                 "supplied by the app (Apple, UIResponder.textInputContextIdentifier, "
                 "https://developer.apple.com/documentation/uikit/uiresponder/textinputcontextidentifier),"
                 " so its form varies. On the tested images Messenger identifiers included the form "
                 "<account id>_<thread key>_0 and WhatsApp identifiers had the form of a JID. Where the "
                 "form is known, a chat type and the chat's identifier or contact name are decoded from "
                 "it."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-17",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("Input Context is the identifier as stored, without the ID_ prefix of its key. A copy in "
                 "an app extension's container (Containers/Data/PluginKitPlugin) gives rows with the "
                 "extension's own bundle id. ctf2020_ios12, hickman_ios13 and fsfull002_ios17 each have "
                 "one row of that kind: a number of 5 or 6 digits under "
                 "com.apple.MobileSMS.MessagesNotificationExtension, with a language and no recorded time."
                 " It is not in the other copies on the image. What the number refers to is not "
                 "established. A further copy under mobile/Library/NanoPreferencesSync/Cache is not read. "
                 "On wilkerson_iphone16_ios26 it holds 2 identifiers that the other copies do not. "
                 "Keyboard Language is the value of the identifier key: text, or an archived "
                 "UIKeyboardInputMode, whose primaryLanguage is shown (13 rows on ctf2020_ios12, 12 on "
                 "hickman_ios13, 2 on fsfull002_ios17). On otto_ios17 one identifier holds a date in place"
                 " of a language; its Keyboard Language is left blank, the date is only in the source "
                 "plist, and what it records is not established.\n"
                 "Recorded is the <key>_SETTIME value in UTC, cut to the whole second, and is empty where "
                 "none was stored. What it marks is not established. Apple documents that UIKit tracks the"
                 " text input mode for an identifier the app supplies and does not describe a stored time;"
                 " whether it is written when a conversation is opened or only when the keyboard is used "
                 "was not tested. Of 9 timed <account id>_<thread key>_0 identifiers on abe_ios16, "
                 "hc_ios17_2, hexordia_ios1651 and iphone11_ios17, 8 are followed by a message that "
                 "account sent in that thread within 136 seconds. On hc_ios17_2 the next one in the "
                 "mailbox is 28 days later. A Recorded time alone does not show that a message was sent.\n"
                 "An identifier can be empty (the key is ID_ alone); what that refers to is not "
                 "established. The copy under mobile/Library/Preferences sits outside any app container, "
                 "so its rows carry no bundle id or container id. On ctf2020_ios12 all 11 of its "
                 "identifiers, and on hickman_ios13 2 of 6, have the form of a phone number, a short code "
                 "or an e-mail address. On the other sample images, and for the other 4 on hickman_ios13, "
                 "they begin with CK_ or IM_, and what those encode is not established. This artifact does"
                 " not resolve them to a conversation.\n"
                 "Chat Type and Chat Party are decoded from the identifier form. On the sample images "
                 "every identifier under a net.whatsapp.* bundle has the form of a WhatsApp JID (local "
                 "part@server). A third-party open-source WhatsApp client library names the servers "
                 "default user (s.whatsapp.net), hidden user (lid), group (g.us), broadcast and newsletter"
                 " (tulir/whatsmeow, types/jid.go, "
                 "https://github.com/tulir/whatsmeow/blob/f6934a9522d752db0b04d17cb33324faa2fc4601/types/jid.go#L23-L30)."
                 " The labels are this artifact's wording: Direct, Direct (linked id), Group, Broadcast "
                 "list and Channel, with Status for status@broadcast. Chat Party is the local part of the "
                 "JID, blank for Status. No newsletter or other broadcast identifier was on the sample "
                 "images, so those two labels are unexercised. An identifier with another server name is "
                 "not decoded.\n"
                 "Under a com.facebook.* bundle, <account id>_<thread key>_0 is split into Account ID and "
                 "the thread key, which Chat Party carries. A thread key that is a contact id in any msys "
                 "mailbox on the image is reported as Direct with the contact's name. The lookup is not "
                 "scoped to the account, so the name can come from another account's mailbox, and the "
                 "first one read is shown. A key that is not a contact but is a thread with 3 or more "
                 "participants is reported as Group; no sample image had one. When the key matches "
                 "neither, Chat Type is blank and Chat Party is the thread key taken from the identifier, "
                 "not a match in the mailbox. That can happen when no mailbox was found (as on "
                 "hickman_ios13), when the thread is not in the mailbox, or when it has fewer than 3 "
                 "participants and its key is not a contact id. Whether an identifier remains after its "
                 "thread is deleted was not tested.\n"
                 "Any other Messenger identifier made of three digit groups is reported with Account ID "
                 "only. The middle group is not always a thread key."),
        "paths": (
            "*/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist",
            "*/Containers/Data/Application/*/Library/Preferences/UITextInputContextIdentifiers.plist",
            "*/Containers/Data/PluginKitPlugin/*/.com.apple.mobile_container_manager.metadata.plist",
            "*/Containers/Data/PluginKitPlugin/*/Library/Preferences/UITextInputContextIdentifiers.plist",
            "*/mobile/Library/Preferences/UITextInputContextIdentifiers.plist",
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "keyboard",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | 34 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 4 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 3 rows",
            "ctf2020_ios12": "iOS 12.4 | 13 rows",
            "dexter_ios18": "iOS 18.3.2 | 24 rows",
            "falken_ios26": "iOS 26.2.1 | 10 rows",
            "felix23_ios16": "iOS 16.5 | 10 rows",
            "felix_ios17": "iOS 17.6.1 | 12 rows",
            "fsfull002_ios17": "iOS 17.1 | 11 rows",
            "hc_ios18_7": "iOS 18.7.8 | 7 rows",
            "hc_ios26": "iOS 26.5.2 | 10 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 4 rows",
            "hickman_ios13": "iOS 13.3.1 | 12 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | 10 rows | 1 Messenger Direct, 1 WhatsApp Direct",
            "iphone11_ios17": "iOS 17.3 | 17 rows | 2 Messenger Direct, 2 WhatsApp Direct",
            "iphone12_ios18": "iOS 18.7 | 4 rows",
            "iphone14plus_ios18": "iOS 18.0 | 3 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 2 rows",
            "jess_ios15": "iOS 15.0.2 | 1 row",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | 37 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
            "belkactf6_tar": "iOS 16.3 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 10 rows",
            "hill_iphone15pro_ios26": "iOS 26.3.1 | 11 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | 15 rows",
        },
    },
}

import os
import re

from scripts.ilapfuncs import (
    artifact_processor,
    convert_plist_date_to_utc,
    does_table_exist_in_db,
    does_view_exist_in_db,
    get_plist_content,
    get_plist_file_content,
    get_sqlite_db_records,
    logfunc,
)

CONTAINER_METADATA = ".com.apple.mobile_container_manager.metadata.plist"
CONTEXT_PLIST = "UITextInputContextIdentifiers.plist"
CONTAINER_FOLDERS = ("Application", "PluginKitPlugin")
KEY_PREFIX = "ID_"
TIME_SUFFIX = "_SETTIME"

# Messenger and Facebook identifiers of the form <account id>_<thread key>_0 hold a thread key.
# In the other forms the middle group is not always a thread key (see the notes), so only the account id is read.
MESSENGER_THREAD_CONTEXT = re.compile(r"^(\d+)_(\d+)_0$")
MESSENGER_ACCOUNT_CONTEXT = re.compile(r"^(\d+)_\d+_\d+$")
MESSENGER_BUNDLE_PREFIX = "com.facebook."
MESSENGER_CONTACTS_TABLE = "contacts"
MESSENGER_PARTICIPANTS_VIEW = "thread_participant_detail"
# A one-to-one thread holds the local user and the other party. Anything above that is
# a group; a group left with two members is not distinguishable here and stays undecoded.
GROUP_MIN_PARTICIPANTS = 3

# WhatsApp writes the chat's JID: <local part>@<server>. The decode is scoped to WhatsApp
# bundles so that a JID-shaped identifier written by another app is not labelled.
WHATSAPP_BUNDLE_PREFIX = "net.whatsapp."
WHATSAPP_JID = re.compile(r"^([^@]*)@([a-z.]+)$")
WHATSAPP_SERVER_TYPES = {
    "s.whatsapp.net": "Direct",
    "lid": "Direct (linked id)",
    "g.us": "Group",
    "broadcast": "Broadcast list",
    "newsletter": "Channel",
}


def _container_id(file_found):
    """The container UUID: the path segment below Containers/Data/Application or PluginKitPlugin.

    Matched as a whole segment. A substring test against the staged absolute path would
    also read the examiner's own folder names.
    """
    parts = os.path.normpath(file_found).split(os.sep)
    for index, part in enumerate(parts):
        if part in CONTAINER_FOLDERS and index >= 2 and parts[index - 1] == "Data" \
                and parts[index - 2] == "Containers" and index + 1 < len(parts):
            return parts[index + 1]
    return ""


def _bundle_ids_by_container(files_found):
    bundle_ids = {}
    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) != CONTAINER_METADATA:
            continue
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue
        bundle_id = plist.get("MCMMetadataIdentifier")
        container_id = _container_id(file_found)
        if bundle_id and container_id:
            bundle_ids[container_id] = bundle_id
    return bundle_ids


def _messenger_lookups(files_found):
    """Contact names by user id and participant counts by thread key, pooled across every
    msys mailbox on the image. Both are keyed by the id as text, since the plist holds text."""
    contacts = {}
    participant_counts = {}
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith(".db"):
            continue
        if does_table_exist_in_db(file_found, MESSENGER_CONTACTS_TABLE):
            for record in get_sqlite_db_records(
                    file_found, f"SELECT id, name FROM {MESSENGER_CONTACTS_TABLE}"):
                if record[0] is None:
                    continue
                contacts.setdefault(str(record[0]), record[1] or "")
        if does_view_exist_in_db(file_found, MESSENGER_PARTICIPANTS_VIEW):
            for record in get_sqlite_db_records(
                    file_found,
                    f"SELECT thread_key, COUNT(*) FROM {MESSENGER_PARTICIPANTS_VIEW} "
                    "GROUP BY thread_key"):
                if record[0] is None:
                    continue
                key = str(record[0])
                participant_counts[key] = max(participant_counts.get(key, 0), record[1])
    return contacts, participant_counts


def _decode_whatsapp(identifier):
    match = WHATSAPP_JID.match(identifier)
    if not match:
        return "", ""
    local_part, server = match.groups()
    if server == "broadcast" and local_part == "status":
        return "Status", ""
    chat_type = WHATSAPP_SERVER_TYPES.get(server, "")
    if not chat_type:
        return "", ""
    return chat_type, local_part


def _decode_messenger(identifier, contacts, participant_counts):
    match = MESSENGER_THREAD_CONTEXT.match(identifier)
    if not match:
        account = MESSENGER_ACCOUNT_CONTEXT.match(identifier)
        return "", "", account.group(1) if account else ""
    account_id, thread_key = match.groups()
    if thread_key in contacts:
        name = contacts[thread_key]
        party = f"{name} ({thread_key})" if name else thread_key
        return "Direct", party, account_id
    if participant_counts.get(thread_key, 0) >= GROUP_MIN_PARTICIPANTS:
        return "Group", thread_key, account_id
    return "", thread_key, account_id


def _decode(identifier, bundle_id, contacts, participant_counts):
    """(chat type, chat party, account id) for an identifier whose form is known."""
    if bundle_id.startswith(MESSENGER_BUNDLE_PREFIX):
        return _decode_messenger(identifier, contacts, participant_counts)
    if bundle_id.startswith(WHATSAPP_BUNDLE_PREFIX):
        chat_type, party = _decode_whatsapp(identifier)
        return chat_type, party, ""
    return "", "", ""


def _keyboard_language(value, source_file):
    """The language text of an identifier key, "" for a value that holds none."""
    kind = type(value).__name__
    if isinstance(value, bytes):  # an archived UIKeyboardInputMode
        archived = get_plist_content(value)
        value = archived.get("primaryLanguage") if isinstance(archived, dict) else None
    if isinstance(value, str):
        return value
    logfunc(f"Keyboard Input Contexts: an identifier in {source_file} holds no keyboard "
            f"language ({kind} value), left blank")
    return ""


@artifact_processor
def keyboardInputContexts(context):
    files_found = context.get_files_found()
    bundle_ids = _bundle_ids_by_container(files_found)
    contacts, participant_counts = _messenger_lookups(files_found)

    data_list = []
    sources = []

    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) != CONTEXT_PLIST:
            continue
        plist = get_plist_file_content(file_found)
        if not isinstance(plist, dict):
            continue

        container_id = _container_id(file_found)
        bundle_id = bundle_ids.get(container_id, "")
        source_file = context.get_relative_path(file_found)

        # One row per context identifier. The language and the time arrive as two
        # separate keys, so collect both before emitting, and emit an identifier that
        # carries only one of them rather than dropping it.
        languages = {}
        times = {}
        for key, value in plist.items():
            if not key.startswith(KEY_PREFIX):
                continue
            if key.endswith(TIME_SUFFIX):
                times[key[len(KEY_PREFIX):-len(TIME_SUFFIX)]] = value
            else:
                languages[key[len(KEY_PREFIX):]] = value

        for identifier in sorted(set(languages) | set(times)):
            recorded = times.get(identifier)
            if recorded is not None:
                recorded = convert_plist_date_to_utc(recorded)
            language = ""
            if identifier in languages:
                language = _keyboard_language(languages[identifier], source_file)
            chat_type, chat_party, account_id = _decode(
                identifier, bundle_id, contacts, participant_counts)
            data_list.append((
                recorded if recorded is not None else "",
                bundle_id,
                identifier,
                chat_type,
                chat_party,
                account_id,
                language,
                container_id,
                source_file,
            ))

        if source_file not in sources:
            sources.append(source_file)

    data_headers = (
        ("Recorded", "datetime"),
        "App Bundle ID",
        "Input Context",
        "Chat Type",
        "Chat Party",
        "Account ID",
        "Keyboard Language",
        "App Container ID",
        "Source File",
    )

    return data_headers, data_list, "\n".join(sources)
