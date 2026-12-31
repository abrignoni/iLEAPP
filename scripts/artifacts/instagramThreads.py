""" instagramThreads """
__artifacts_v2__ = {
    "instagram_threads": {
        "name": "Instagram Threads",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "senderColumn": "Sender Display Label",
                "directionColumn": "Viewer ID equals Sender PK",
                "directionSentValue": 1,
                "timeColumn": "Timestamp"
            }
        },
        "description": "Message records in the Instagram app's DirectSQLiteDatabase, decoded from each row's archive. A message stored in the databases of two app containers gives one row for each. Only the first reaction of a message is reported.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2021-03-09",
        "last_update_date": "2026-12-29",
        "requirements": "",
        "category": "Social Media",
        "notes": "App Container is the MCMMetadataIdentifier value (the app's bundle id) in the "
                 "metadata plist of the app container the database came from. If that plist is "
                 "missing, unreadable or holds no identifier, it is the container's folder name, "
                 "which did not happen on the tested images. On hickman_ios14 the containers of "
                 "two apps hold the same 30 messages, so the row count can exceed the number of "
                 "messages. Sender Display Label is looked up by Sender ID in the users and "
                 "inviter records of the thread metadata in the same database. It holds the "
                 "stored full name when there is one, otherwise the stored top-level userName. "
                 "The username key inside userDict, seen on the iOS 18 images, is not read. The "
                 "label is blank when the sender is not in those records, or when neither name is "
                 "found. It is not a verified username or ownership identifier. Viewer ID equals "
                 "Sender PK is computed by this module: 1 when the message's stored senderPk "
                 "equals the stored VIEWER_ID of its thread row, 0 otherwise. It is not a stored "
                 "direction flag. Timestamp is the message's stored serverTimestamp, DM Reaction "
                 "Server Timestamp is the reaction's stored server time and Shared Media URL "
                 "Expiration Date is the stored expiration_date of the first image version. All "
                 "three are shown in UTC with the sub-second part dropped, and which event the "
                 "two server times mark is not established. The expiration date is blank on the "
                 "older stores tested, which hold none. Message is the stored string of the "
                 "message content. Shared-content records can keep their text under other keys, "
                 "which are not reported, so a blank Message does not mean the record holds no "
                 "text. A message whose thread has no row in the threads table is not reported, "
                 "and none was found on the tested images. Only the first reaction in the array "
                 "is read, and no tested message holds more than one. It is read under either of "
                 "the two sets of key names seen in the tested stores (emojiUnicode or "
                 "USER_BASED_REACTION_EMOJI_UNICODE, and the matching time and user keys). Shared "
                 "Media ID, URL and expiration date are read only for a permanent photo, the URL "
                 "and date from the first entry of its stored image versions. Other stored "
                 "versions and other media kinds are not reported. VOIP Title is the stored "
                 "voipTitle of a thread activity message. Account ID is the stored VIEWER_ID of "
                 "the message's thread row, the same value the Viewer ID equals Sender PK column "
                 "compares the sender against. Account ID was one value in every database read, "
                 "both app containers on hickman_ios14 included, and the DirectSQLiteDatabase file "
                 "is named with this same id. It is kept because it identifies that account and is "
                 "part of the Conversation Key. Conversation Key is built by this module from "
                 "the App Container, the Account ID and the Thread ID. LAVA groups the conversation "
                 "view by it, so a thread copied into a second app container stays a separate "
                 "conversation: on hickman_ios14 the com.burbn.instagram and com.burbn.threads "
                 "containers hold the same thread ids, which the Thread ID alone did not separate. "
                 "Source lists every database read, "
                 "including any that gave no rows.",
        "paths": (
            "*/mobile/Containers/Data/Application/*/Library/Application Support/DirectSQLiteDatabase/*.db*",
            "*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist",
        ),
        "output_types": "standard",
        "artifact_icon": "brand-instagram",
        "sample_data": {
            "hickman_ios15": "75 rows; includes messages, VOIP call activity, and conversation view fields",
            "ctf2020_ios12": "iOS 12.4 | com.burbn.instagram | 1 row",
            "dexter_ios18": "iOS 18.3.2 | Instagram 400.0.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Instagram 282.0 | 4 rows",
            "hc_ios18_7": "iOS 18.7.8 | Instagram 425.0.0 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | Instagram 341.0.1 | 42 rows",
            "iphone12_ios18": "iOS 18.7 | Instagram 408.0.0 | 20 rows",
            "iphone14plus_ios18": "iOS 18.0 | Instagram 409.1.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Instagram 344.0.9 | 11 rows",
            "abe_ios16": "iOS 16.5 | Instagram 288.1 | 24 rows",
            "hickman_ios13": "iOS 13.3.1 | Instagram 135.0, Threads from Instagram 135.0 | 30 rows",
            "hickman_ios14": "iOS 14.3 | Instagram 172.0, Threads from Instagram 172.0 | 60 rows",
        },
    },
    "instagram_calls": {
        "name": "Instagram Threads Calls",
        "description": "Thread activity messages in the Instagram app's DirectSQLiteDatabase that carry a VOIP title, with the title and video call id as stored. A row is one activity message, not one call.",
        "author": "@AlexisBrignoni",
        "creation_date": "2021-03-09",
        "last_update_date": "2026-12-29",
        "requirements": "",
        "category": "Social Media",
        "notes": "One Video Chat ID can appear on several rows, so count distinct Video Chat ID "
                 "values, not rows. The same message gives one row for each app container that "
                 "holds a copy of it. App Container is the MCMMetadataIdentifier value (the app's "
                 "bundle id) in the metadata plist of the app container the database came from. "
                 "If that plist is missing, unreadable or holds no identifier, it is the "
                 "container's folder name, which did not happen on the tested images. Audio Only "
                 "Flag is the stored threadHasAudioOnlyCall true or false value of the activity "
                 "message, and is blank when the message does not store one. VOIP Title is the "
                 "stored voipTitle. Timestamp is the stored serverTimestamp of the activity "
                 "message, shown in UTC with the sub-second part dropped. Whether it marks the "
                 "start, the end or another point of the call is not established. The stored "
                 "event type of the activity message (voipEventType) is not reported. Sender "
                 "Display Label is looked up by Sender ID in the users and inviter records of the "
                 "thread metadata in the same database and holds the stored full name when there "
                 "is one, otherwise the stored top-level userName. It is blank when the sender is "
                 "not in those records, or when neither name is found. It is not a verified "
                 "username. Account ID is the stored VIEWER_ID of the activity message's thread "
                 "row. Account ID was one value in every database read, and the "
                 "DirectSQLiteDatabase file is named with this same id. It is kept to identify "
                 "that account.",
        "paths": (
            "*/mobile/Containers/Data/Application/*/Library/Application Support/DirectSQLiteDatabase/*.db*",
            "*/mobile/Containers/Data/Application/*/.com.apple.mobile_container_manager.metadata.plist",
        ),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "hickman_ios15": "25 rows; VOIP call activity extracted from Threads messages",
            "ctf2020_ios12": "iOS 12.4 | com.burbn.instagram | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Instagram 400.0.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Instagram 282.0 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Instagram 425.0.0 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | Instagram 341.0.1 | 13 rows",
            "iphone12_ios18": "iOS 18.7 | Instagram 408.0.0 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | Instagram 409.1.0 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Instagram 344.0.9 | 0 rows",
            "abe_ios16": "iOS 16.5 | Instagram 288.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | Instagram 135.0, Threads from Instagram 135.0 | 10 rows",
            "hickman_ios14": "iOS 14.3 | Instagram 172.0, Threads from Instagram 172.0 | 22 rows",
        },
    },
}

import plistlib
import re
from xml.parsers.expat import ExpatError

from scripts.ilapfuncs import (
    artifact_processor,
    convert_plist_date_to_utc,
    get_plist_content,
    get_sqlite_db_records,
    logfunc,
)

from datetime import datetime as _dt

_CONTAINER_METADATA = ".com.apple.mobile_container_manager.metadata.plist"
_CONTAINER_RE = re.compile(r"^(.*/Containers/Data/Application/([^/]+))/")

def _safe_plist_date(value):
    """Convert plist <date> objects to UTC; pass strings/None through unchanged."""
    return convert_plist_date_to_utc(value) if isinstance(value, _dt) else value



def _database_files(context):
    return [
        str(file_found)
        for file_found in context.get_files_found()
        if str(file_found).endswith(".db")
    ]


def _container_bundles(context):
    """Map each app container folder to the bundle id in its metadata plist."""
    bundles = {}
    for file_found in context.get_files_found():
        path = str(file_found).replace("\\", "/")
        match = _CONTAINER_RE.match(path)
        if not match or path != f"{match.group(1)}/{_CONTAINER_METADATA}":
            continue
        try:
            with open(file_found, "rb") as handle:
                plist = plistlib.load(handle)
        except (OSError, ValueError, TypeError, OverflowError, ExpatError, plistlib.InvalidFileException) as error:
            logfunc(f"Instagram: could not read a container metadata plist: {error}")
            continue
        identifier = plist.get("MCMMetadataIdentifier") if isinstance(plist, dict) else None
        if identifier:
            bundles[match.group(1)] = identifier
    return bundles


def _app_container(file_found, bundles):
    """Bundle id of the container a database sits in, or the container's folder name."""
    match = _CONTAINER_RE.match(str(file_found).replace("\\", "/"))
    if not match:
        return ""
    return bundles.get(match.group(1), match.group(2))


def _first_reaction(reactions):
    """Emoji, server time and user id of the first reaction, under either set of key names."""
    reaction = reactions[0]
    emoji = reaction.get("emojiUnicode") or reaction.get("USER_BASED_REACTION_EMOJI_UNICODE")
    timestamp = reaction.get("serverTimestamp") or reaction.get("USER_BASED_REACTION_SERVER_TIMESTAMP")
    user_id = reaction.get("userId") or reaction.get("USER_BASED_REACTION_USER_ID")
    return emoji, _safe_plist_date(timestamp), user_id


def _source_path(context, files_found):
    if not files_found:
        return ''
    return '\n'.join(context.get_relative_path(file_found) for file_found in files_found)


def _add_user(userdict, user):
    if not isinstance(user, dict):
        return

    user_data = user.get("NSDictionary<NSString *, id>*userDict", {})
    user_pk = user_data.get("pk") or user.get("pk")
    if not user_pk:
        return

    user_full = (
        user_data.get("full_name")
        or user.get("fullName")
        or user.get("userName")
    )
    userdict[user_pk] = user_full


def _build_userdict(db_records):
    userdict = {}
    for row in db_records:
        plist = get_plist_content(row[0])
        if not isinstance(plist, dict):
            continue

        for user in plist.get("NSArray<IGUser *>*users", []):
            _add_user(userdict, user)

        inviter = plist.get("IGUser*inviter_DEPRECATED") or plist.get("IGUser*inviter")
        _add_user(userdict, inviter)

    return userdict


def _nested_get(value, *keys):
    for key in keys:
        try:
            value = value[key]
        except (IndexError, KeyError, TypeError):
            return None
    return value


@artifact_processor
def instagram_threads(context):
    """ see artifact description """
    files_found = _database_files(context)
    source_path = _source_path(context, files_found)
    query = """
        SELECT
        METADATA
        FROM THREADS
    """

    query_2 = """
        SELECT
        MESSAGES.MESSAGE_ID,
        MESSAGES.THREAD_ID,
        MESSAGES.ARCHIVE,
        THREADS.VIEWER_ID
        FROM MESSAGES, THREADS
        WHERE MESSAGES.THREAD_ID = THREADS.THREAD_ID
    """

    data_list = []
    bundles = _container_bundles(context)
    for file_found in files_found:
        app_container = _app_container(file_found, bundles)
        db_records = get_sqlite_db_records(file_found, query)
        userdict = _build_userdict(db_records)
        db_records_2 = get_sqlite_db_records(file_found, query_2)

        for row in db_records_2:
            plist = get_plist_content(row[2])
            if not isinstance(plist, dict):
                continue

            sender_pk = ""
            server_timestamp = ""
            thread_id = ""
            message = ""
            video_chat_title = ""
            video_chat_call_id = ""
            dm_reaction = ""
            reaction_server_timestamp = ""
            reaction_user_id = ""
            shared_media_id = ""
            shared_media_url = ""
            shared_media_url_expiration_date = ""
            was_sent = None

            # Messages
            metadata = plist["IGDirectPublishedMessageMetadata*metadata"]
            content = plist["IGDirectPublishedMessageContent*content"]
            sender_pk = metadata["NSString*senderPk"]
            # Calculating directionColumn for LAVA Coversations View
            if int(sender_pk) == int(row[3]):
                was_sent = 1
            else:
                was_sent = 0

            thread_id = metadata["NSString*threadId"]
            server_timestamp = metadata["NSDate*serverTimestamp"]
            server_timestamp = _safe_plist_date(server_timestamp)
            message = content.get("NSString*string")

            # VOIP calls
            thread_activity = content.get("IGDirectThreadActivityAnnouncement*threadActivity")
            if thread_activity is not None:
                video_chat_title = thread_activity.get("NSString*voipTitle")
                video_chat_call_id = thread_activity.get("NSString*videoCallId")

            # Reactions
            reactions = plist["NSArray<IGDirectMessageReaction *>*reactions"]
            if reactions:
                dm_reaction, reaction_server_timestamp, reaction_user_id = _first_reaction(reactions)

            # Shared media
            media = content.get("IGDirectPublishedMessageMedia*media")
            if media:
                shared_media_id = _nested_get(
                    media,
                    "IGDirectPublishedMessagePermanentMedia*permanentMedia",
                    "IGPhoto*photo",
                    "kIGPhotoMediaID",
                )
                shared_media_url = _nested_get(
                    media,
                    "IGDirectPublishedMessagePermanentMedia*permanentMedia",
                    "IGPhoto*photo",
                    "imageVersions",
                    0,
                    "url",
                    "NS.relative",
                )
                shared_media_url_expiration_date = _nested_get(
                    media,
                    "IGDirectPublishedMessagePermanentMedia*permanentMedia",
                    "IGPhoto*photo",
                    "imageVersions",
                    0,
                    "expiration_date",
                )
                shared_media_url_expiration_date = _safe_plist_date(
                    shared_media_url_expiration_date
                )

            user = userdict.get(sender_pk, "")
            account_id = "" if row[3] is None else str(row[3])
            conversation_key = f"{app_container}/{account_id}/{thread_id}"

            data_list.append(
                (
                    server_timestamp,
                    reaction_server_timestamp,
                    shared_media_url_expiration_date,
                    was_sent,
                    user,
                    message,
                    sender_pk,
                    thread_id,
                    account_id,
                    video_chat_title,
                    video_chat_call_id,
                    dm_reaction,
                    reaction_user_id,
                    shared_media_id,
                    shared_media_url,
                    app_container,
                    conversation_key,
                )
            )

    data_headers = (
        ("Timestamp", "datetime"),
        ("DM Reaction Server Timestamp", "datetime"),
        ("Shared Media URL Expiration Date", "datetime"),
        "Viewer ID equals Sender PK",
        "Sender Display Label",
        "Message",
        "Sender ID",
        "Thread ID",
        "Account ID",
        "VOIP Title",
        "Video Chat ID",
        "DM Reaction",
        "Reaction User ID",
        "Shared Media ID",
        "Shared Media URL",
        "App Container",
        "Conversation Key",
    )

    return data_headers, data_list, source_path


@artifact_processor
def instagram_calls(context):
    """ see artifact description """
    files_found = _database_files(context)
    source_path = _source_path(context, files_found)
    query = """
        SELECT
        METADATA
        FROM THREADS
    """

    query_2 = """
        SELECT
        MESSAGES.MESSAGE_ID,
        MESSAGES.THREAD_ID,
        MESSAGES.ARCHIVE,
        THREADS.VIEWER_ID
        FROM MESSAGES, THREADS
        WHERE MESSAGES.THREAD_ID = THREADS.THREAD_ID
    """

    data_list = []
    bundles = _container_bundles(context)
    for file_found in files_found:
        app_container = _app_container(file_found, bundles)
        db_records = get_sqlite_db_records(file_found, query)
        userdict = _build_userdict(db_records)
        db_records_2 = get_sqlite_db_records(file_found, query_2)

        for row in db_records_2:
            plist = get_plist_content(row[2])
            if not isinstance(plist, dict):
                continue

            sender_pk = ""
            server_timestamp = ""
            video_chat_title = ""
            video_chat_call_id = ""
            audio_only = ""

            # Messages
            metadata = plist["IGDirectPublishedMessageMetadata*metadata"]
            content = plist["IGDirectPublishedMessageContent*content"]
            sender_pk = metadata["NSString*senderPk"]
            server_timestamp = metadata["NSDate*serverTimestamp"]
            server_timestamp = _safe_plist_date(server_timestamp)

            # VOIP calls
            thread_activity = content.get("IGDirectThreadActivityAnnouncement*threadActivity")
            if thread_activity is not None:
                video_chat_title = thread_activity.get("NSString*voipTitle")
                video_chat_call_id = thread_activity.get("NSString*videoCallId")
                audio_only = thread_activity.get("BOOLthreadHasAudioOnlyCall", "")

            user = userdict.get(sender_pk, "")
            account_id = "" if row[3] is None else str(row[3])

            if video_chat_title:
                data_list.append(
                    (
                        server_timestamp,
                        sender_pk,
                        account_id,
                        user,
                        video_chat_title,
                        video_chat_call_id,
                        str(audio_only),
                        app_container,
                    )
                )

    data_headers = (
        ("Timestamp", "datetime"),
        "Sender ID",
        "Account ID",
        "Sender Display Label",
        "VOIP Title",
        "Video Chat ID",
        "Audio Only Flag",
        "App Container",
    )

    return data_headers, data_list, source_path
