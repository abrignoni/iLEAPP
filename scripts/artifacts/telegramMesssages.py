""" telegramMessages """
__artifacts_v2__ = {
    "telegramMessages": {
        "name": "Telegram Messages",
        "description": (
            "Parses Telegram messages, including text, media, and forwarding information, "
            "from each account's local Postbox database (postbox/db/db_sqlite). The Chat/Chat ID columns identify the conversation; "
            "the Author/Author ID columns identify the sender of each individual message. "
            "Direction is Incoming when the stored flags carry the Incoming bit and Outgoing "
            "otherwise, so Outgoing does not show that a message was delivered. Account ID is the number in the account folder name the database "
            "was read from."
        ),
        "author": "Stek29 / Victor Oreshkin, updated by @AlexisBrignoni, @JamesHabben, Claude",
        "creation_date": "2023-05-01", # Placeholder, original date unknown
        "last_update_date": "2026-12-22",
        "requirements": "Python packages: mmh3",
        "category": "Messaging",
        "notes": "Original Gist: "
                 "https://gist.github.com/stek29/8a7ac0e673818917525ec4031d77a713/"
                 "9cb766ed4f977d55ccd0187024be92eac11b65ba (the newest revision on 3 October "
                 "2026; the revision this module was written from is not recorded). This module "
                 "reads the db_sqlite file of every account under telegram-data. Account ID "
                 "is taken from the account folder name. Peer names, referenced media records "
                 "and media files are looked up inside the same account folder as the message. "
                 "Media files are linked from that account's postbox/media directory by file "
                 "name. A database that raises an SQLite error is named in the run log; rows "
                 "read from it before the error are kept. A media entry the decoder cannot "
                 "read, whether embedded in the message or referenced from it, is named in the "
                 "run log and the row's Media and Action Details says it could not be read; the "
                 "message row is kept. This handling was exercised on constructed test data; no "
                 "tested image produced such an entry. The located-at path lists every "
                 "database read. Client source lines cited below are at Telegram-iOS 6ad963e5. "
                 "Timestamp is the time in the key of the message table (t7), in Unix seconds, "
                 "shown in UTC (key layout: MessageHistoryTable.swift lines 122 to 127). On a message from the server it is the date the server gave "
                 "(StoreMessage_Telegram.swift line 1485). On a message the client creates the "
                 "client sets it: its server-adjusted clock for an ordinary Local message (EnqueueMessage.swift "
                 "line 753), the scheduled time for a ScheduledLocal message and 0 for a "
                 "QuickReplyLocal one (same file, lines 958 to 970), which shows as 1 January 1970. Original Message "
                 "Timestamp and Forward From are the date and author in the forward header of a "
                 "forwarded message. The Telegram API describes that date as when the message was "
                 "originally sent (core.telegram.org/constructor/messageFwdHeader, read on 22 December 2026), and "
                 "the client stores it (StoreMessage_Telegram.swift lines 1176 and 1213 to 1217), so it is not "
                 "the time of forwarding. Media and Action Details shows the message namespace when "
                 "it is not 0 (Cloud), as the stored number and the client's name for it: 1 Local, "
                 "2 SecretIncoming, 3 ScheduledCloud, 4 ScheduledLocal, 5 QuickReplyCloud, 6 "
                 "QuickReplyLocal, 7 EphemeralLocal (SyncCore_Namespaces.swift lines 6 to 13). "
                 "Local does not by itself mean the device user wrote the message: the client also "
                 "stores a service notification as an incoming Local message "
                 "(AccountStateManagementUtils.swift lines 1202 to 1273). 9 rows on abe_ios16 are "
                 "namespace 1, all Incoming; dexter_ios18, hc_ios17_2, iphone11_ios17 and "
                 "otto_ios17 hold only namespace 0. The same column names the Unsent, Failed and "
                 "Sending flags when set (Postbox Message.swift lines 487 to 491). That part "
                 "follows the source; none of the three flags was set on those 5 images. In the "
                 "client's TelegramMediaMap record 'bt' is liveBroadcastingTimeout, printed here as "
                 "'bt (liveBroadcastingTimeout)' with the stored number and no unit, and 'hdg' "
                 "is heading (SyncCore_TelegramMediaMap.swift lines 159 to 189). A location is "
                 "labelled Dynamic Location Update when either is present and Static Location "
                 "otherwise; both labels are this module's wording, not stored values. Accuracy is "
                 "printed in meters and heading in degrees, as the Telegram API describes them "
                 "(core.telegram.org/constructor/geoPoint and messageMediaGeoLive, read on 22 December 2026). Venue details "
                 "are read from the 've' object of the same "
                 "record: 'ti' title, 'ad' address, 'pr' provider, 'id' and 'ty' type (same "
                 "file, lines 82 to 102). The venue reading follows that source and was not "
                 "exercised on a tested image. A photo message can reference several representations, "
                 "each with its own file name, so every representation of an image is offered to the "
                 "file search rather than the largest alone. When only a file with the _partial "
                 "suffix is found under the names the message references, that file is attached and "
                 "the row says so. The client keeps a resource under a partial path ending in "
                 "_partial and a complete path without it (MediaBox.swift line 241). It also "
                 "reports a _partial file of the full size as local in one status check (same file, line 478). This "
                 "module does not check whether a _partial file holds the whole media. "
                 "File, image and webpage IDs shorter than 12 bytes "
                 "remain unknown; nonempty short IDs are logged with media type and byte length. "
                 "Message text and independently decoded media metadata are retained. The file ID "
                 "case was exercised on constructed test data, the image and webpage cases were not; "
                 "no tested image produced a short ID. A database with no message table (t7) gives "
                 "no rows and is noted in the run log by account id.",
        "paths": (
            '*/telegram-data/account-*/postbox/db/db_sqlite*',
            '*/telegram-data/account-*/postbox/media/**'
        ),
        "output_types": "standard",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Chat ID",
                "conversationLabelColumn": "Chat",
                "textColumn": "Text",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Author",
                "sentMessageLabelColumn": "Author",
                "mediaColumn": "Media"
            }
        },
        "artifact_icon": "brand-telegram",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Telegram Messenger 12.0 | 57 rows",
            "felix_ios17": "iOS 17.6.1 | Telegram Messenger 11.0.2 | 1 row",
            "fsfull002_ios17": "iOS 17.1 | Telegram Messenger 9.6.3 | 33 rows",
            "hc_ios18_7": "iOS 18.7.8 | Telegram Messenger 12.6.3 | 11 rows",
            "hc_ios17_2": "iOS 17.2.1 | Telegram Messenger 10.1.2 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | Telegram Messenger 10.14.2 | 250 rows",
            "otto_ios17": "iOS 17.5.1 | Telegram Messenger 11.0 | 1687 rows",
            "abe_ios16": "iOS 16.5 | Telegram Messenger 9.6.3 | 1308 rows",
            "felix23_ios16": "iOS 16.5 | Telegram Messenger 9.6.3 | 50 rows",
            "hickman_ios13": "iOS 13.3.1 | Telegram Messenger 6.0 | 20 rows",
            "hickman_ios14": "iOS 14.3 | Telegram Messenger 7.4.1 | 58 rows",
        }
    }
}


import datetime
import os
import re
import sqlite3
import io
import struct
import enum
import mmh3

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_media, logfunc

# A media entry the decoder cannot read raises one of these: struct.error on a short
# read, ValueError on an unknown value or entry type or a referenced media record that
# is not found. The entry is reported as unreadable and the message row is kept.
MEDIA_DECODE_ERRORS = (ValueError, struct.error)
UNREADABLE_MEDIA = object()

# Namespaces.Message, SyncCore_Namespaces.swift lines 6 to 13 at Telegram-iOS 6ad963e5.
CLOUD_NAMESPACE = 0
MESSAGE_NAMESPACES = {
    1: 'Local',
    2: 'SecretIncoming',
    3: 'ScheduledCloud',
    4: 'ScheduledLocal',
    5: 'QuickReplyCloud',
    6: 'QuickReplyLocal',
    7: 'EphemeralLocal',
}


def error_name(err):
    """struct.error's own name is the bare word 'error', which says nothing in a log."""
    return 'struct.error' if isinstance(err, struct.error) else type(err).__name__

# Code courtesy of Stek29 / Victor Oreshkin
# Github: https://gist.github.com/stek29
# Code: https://gist.github.com/stek29/8a7ac0e673818917525ec4031d77a713

@artifact_processor
def telegramMessages(context):
    """ see artifact description """
    data_headers = [
        ('Timestamp', 'datetime'),
        ('Original Message Timestamp', 'datetime'),
        'Direction',
        'Author',
        'Chat',
        'Text',
        ('Media', 'media'),
        'Chat ID',
        'Thread ID',
        'Author ID',
        'Media and Action Details',
        'Forward From',
        'Account ID',
    ]
    source_paths = []

    data_list = []

    # Initialize caches here to avoid mutable default argument issues
    # These caches will be passed to helper functions
    # They are rebuilt for each account so one account's records and files
    # are never used for another account's messages.

    # Inner classes and enums (byteutil, MessageDataFlags, FwdInfoFlags, etc.)
    # These are self-contained and should not need modification for this refactor.
    # Ensure they are defined within or accessible to telegramMessages if they weren't top-level already.
    # They are defined at the module level in the original script, so they are accessible.
    # (Definitions of byteutil, enums, MessageIndex, PostboxDecoder,
    # Decodeable, and specific media classes follow)

    class byteutil:
        def __init__(self, buffer, endian='<'):
            self.endian = endian
            self.buf = buffer

        def read_fmt(self, fmt):
            fmt = self.endian + fmt
            data = self.buf.read(struct.calcsize(fmt))
            return struct.unpack(fmt, data)[0]

        def read_int8(self):
            return self.read_fmt('b')
        def read_uint8(self):
            return self.read_fmt('B')

        def read_int32(self):
            return self.read_fmt('i')
        def read_uint32(self):
            return self.read_fmt('I')

        def read_int64(self):
            return self.read_fmt('q')
        def read_uint64(self):
            return self.read_fmt('Q')

        def read_bytes(self):
            slen = self.read_int32()
            return self.buf.read(slen)
        def read_str(self):
            return self.read_bytes().decode('utf-8')

        def read_short_bytes(self):
            slen = self.read_uint8()
            return self.buf.read(slen)
        def read_short_str(self):
            return self.read_short_bytes().decode('utf-8')

        def read_double(self):
            return self.read_fmt('d')

    def murmur(d):
        return mmh3.hash(d, seed=4157243346)

    class MessageDataFlags(enum.IntFlag):
        GloballyUniqueId = 1 << 0
        GlobalTags = 1 << 1
        GroupingKey = 1 << 2
        GroupInfo = 1 << 3
        LocalTags = 1 << 4
        ThreadId = 1 << 5

    class FwdInfoFlags(enum.IntFlag):
        SourceId = 1 << 1
        SourceMessage = 1 << 2
        Signature = 1 << 3
        PsaType = 1 << 4
        Flags = 1 << 5

    class MessageFlags(enum.IntFlag):
        Unsent = 1
        Failed = 2
        Incoming = 4
        TopIndexable = 16
        Sending = 32
        CanBeGroupedIntoFeed = 64
        WasScheduled = 128
        CountedAsIncoming = 256

    class MessageTags(enum.IntFlag):
        PhotoOrVideo = 1 << 0
        File = 1 << 1
        Music = 1 << 2
        WebPage = 1 << 3
        VoiceOrInstantVideo = 1 << 4
        UnseenPersonalMessage = 1 << 5
        LiveLocation = 1 << 6
        Gif = 1 << 7
        Photo = 1 << 8
        Video = 1 << 9
        Pinned = 1 << 10

    class MessageIndex:
        def __init__(self, peerId, namespace, mid, timestamp):
            self.peerId = peerId
            self.namespace = namespace
            self.id = mid
            self.timestamp = timestamp

        @classmethod
        def from_bytes(cls, b):
            bio = byteutil(io.BytesIO(b), endian='>')
            peerId = bio.read_int64()
            namespace = bio.read_int32()
            timestamp = bio.read_int32()
            mid = bio.read_int32()
            return cls(peerId, namespace, mid, timestamp)

        def as_bytes(self):
            return struct.pack('>qiii', self.peerId, self.namespace, self.timestamp, self.id)

        def __repr__(self):
            return f'ns:{self.namespace} pr:{self.peerId} id:{self.id} ts:{self.timestamp}'

    # Helper functions now take `con` and caches explicitly
    def get_peer(peer_id, con, cache):
        if peer_id in cache:
            return cache[peer_id]
        cur = con.cursor()
        try:
            cur.execute("SELECT value FROM t2 WHERE key = ? ORDER BY key LIMIT 1", (peer_id,))
            v = cur.fetchone()
            if v is None:
                cache[peer_id] = None
                return None
            data = PostboxDecoder(v[0]).decodeRootObject()
            cache[peer_id] = data
            return data
        finally:
            cur.close()

    def get_ref_media(ns, mid, con, cache, message_idx_for_ref_lookup):
        # Added message_idx for context in read_media_entry
        key = (ns, mid)
        if key in cache:
            return cache[key]
        rawKey = struct.pack('>iq', ns, mid)

        cur = con.cursor()
        try:
            cur.execute("SELECT value FROM t6 WHERE key = ? ORDER BY key LIMIT 1", (rawKey,))
            v = cur.fetchone()
            if v is None:
                cache[key] = None
                return None

            data_bytes = v[0]
            bio = byteutil(io.BytesIO(data_bytes))
            # Pass con and caches down if read_media_entry needs them for get_message
            try:
                media_data = read_media_entry(key, bio, con, cache, message_idx_for_ref_lookup)
            except MEDIA_DECODE_ERRORS as err:
                # One unreadable media record costs its own entry, not the artifact.
                logfunc(f'Telegram messages: referenced media ns={ns}, id={mid} '
                        f'could not be read ({error_name(err)}: {err})')
                media_data = UNREADABLE_MEDIA
            cache[key] = media_data
            # refcnt = bio.read_int32() # refcnt not used elsewhere
            return media_data
        finally:
            cur.close()

    def get_message(idx: MessageIndex, con_param):
        cur = con_param.cursor()
        try:
            cur.execute("SELECT value FROM t7 WHERE key = ? ORDER BY key LIMIT 1", (idx.as_bytes(),))
            v = cur.fetchone()
            if v is None:
                return None
            # Pass con_param to read_intermediate_message if it needs it for PostboxDecoder or further calls
            return read_intermediate_message(v[0], con_param)
        finally:
            cur.close()

    def get_all_messages(con_param, f=None, decode=True):
        cur = con_param.cursor()
        try:
            cur.execute("SELECT key, value FROM t7 ORDER BY key")
            for key, value in cur:
                idx = MessageIndex.from_bytes(key)

                if f is not None and not f(idx):
                    continue

                if decode:
                    # Pass con_param to read_intermediate_message
                    msg = read_intermediate_message(value, con_param)
                else:
                    msg = value
                yield idx, msg
        finally:
            cur.close()

    class MediaEntryType(enum.Enum):
        Direct = 0
        MessageReference = 1

    def read_media_entry(key, bio, con_param, _media_cache_param, message_idx_param):
        # _media_cache_param kept for signature symmetry
        typ = MediaEntryType(bio.read_uint8())
        if typ == MediaEntryType.Direct:
            data_bytes = bio.read_bytes()
            # Pass con_param to PostboxDecoder if it needs it, assumed not for now
            data_obj = PostboxDecoder(data_bytes).decodeRootObject()
            return data_obj
        elif typ == MediaEntryType.MessageReference:
            idPeerId = bio.read_int64()
            idNamespace = bio.read_int32()
            idId = bio.read_int32()
            idTimestamp = bio.read_int32()
            idx_ref = MessageIndex(idPeerId, idNamespace, idId, idTimestamp)
            # Use get_message with passed con_param
            msg_ref = get_message(idx_ref, con_param)
            if msg_ref and 'embeddedMedia' in msg_ref:
                for m_item in msg_ref['embeddedMedia']:
                    if hasattr(m_item, 'mediaId') and m_item.mediaId == key:
                        return m_item
            # If not found in primary message, use the passed message_idx_param as context
            # This part is complex, original code used message_idx (from get_ref_media context)
            # implicitly for exception
            # Let's try to find it in the original message context if not in the direct reference message
            if message_idx_param:
                msg_orig_context = get_message(message_idx_param, con_param)
                if msg_orig_context and 'embeddedMedia' in msg_orig_context:
                    for m_item_orig in msg_orig_context['embeddedMedia']:
                        if hasattr(m_item_orig, 'mediaId') and m_item_orig.mediaId == key:
                            return m_item_orig

            raise ValueError(
                f'Referenced media {key} not found in message {idx_ref} or '
                f'original context {message_idx_param}'
            )
        else:
            raise ValueError(f'Invalid mediaentrytype {typ}')

    def peer_str(peerId, con_param, cache_param): # Added con_param, cache_param
        peer = get_peer(peerId, con_param, cache_param)
        if peer is None:
            return f"Unknown ({peerId})"
        if 'fn' in peer: # Check if 'fn' key exists
            peerName = f"{peer.get('fn', '')} {peer.get('ln', '')}".strip()
        elif 't' in peer: # Check if 't' key exists
            peerName = peer.get('t', '')
        else:
            peerName = 'Unknown'
        un_val = peer.get('un', '')
        return f"{peerName} (@{un_val} {peerId})" if un_val else f"{peerName} ({peerId})"

    def print_media_info(m): # Renamed from print_media to avoid confusion, returns dict
        text_for_report = ''
        searchable_filename = None

        if (
            isinstance(m, TelegramMediaFile)
            and hasattr(m, 'resource')
            and isinstance(m.resource, CloudDocumentMediaResource)
        ):
            res = m.resource
            file_name_attr = getattr(res, 'fileName', 'N/A')
            mime_type_attr = getattr(m, 'mimeType', 'N/A')
            unique_id_attr = getattr(res, 'uniqueId', 'N/A')
            text_for_report = (
                f"File: {file_name_attr} "
                f"(MIME: {mime_type_attr}, ID: {unique_id_attr})"
            )

            searchable_filename = unique_id_attr
            if not searchable_filename and file_name_attr != 'N/A':
                searchable_filename = file_name_attr

        elif isinstance(m, TelegramMediaImage) and hasattr(m, 'representations'):
            reps = [
                rep for rep in m.representations
                if (
                    isinstance(rep, TelegramMediaImageRepresentation)
                    and hasattr(rep, 'resource')
                )
            ]
            reps.sort(
                key=lambda x: getattr(x, 'height', 0) * getattr(x, 'width', 0),
                reverse=True
            )
            candidates = [
                getattr(rep.resource, 'uniqueId', None) for rep in reps
                if isinstance(rep.resource, CloudPhotoSizeMediaResource)
            ]
            candidates = [c for c in candidates if c]
            if candidates:
                # Each representation is a different stored size of the same
                # photo and each has its own file name. The device keeps only
                # the sizes it downloaded, so every size is offered to the file
                # search, largest first, rather than the largest alone.
                text_for_report = f"Image: ID {candidates[0]}"
                searchable_filename = candidates
            else:
                text_for_report = "Image: Malformed representation or resource"

        elif isinstance(m, TelegramMediaWebpage):
            url = getattr(m, 'url', None) or getattr(m, 'pendingUrl', 'N/A')
            text_for_report = f"Webpage: {url}"

        elif isinstance(m, TelegramMediaAction):
            text_for_report = f"Action: {m}"

        elif isinstance(m, dict) and 'la' in m and 'lo' in m:
            lat = m.get('la')
            lon = m.get('lo')
            location_type_str = "Location"
            # Format coords to a reasonable number of decimal places
            details = [f"Lat: {lat}", f"Lon: {lon}"]

            heading = m.get('hdg')
            accuracy = m.get('acc')
            period_bt = m.get('bt') # liveBroadcastingTimeout in TelegramMediaMap

            # MapVenue object, keys per SyncCore_TelegramMediaMap.swift
            venue = m.get('ve') if isinstance(m.get('ve'), dict) else {}
            venue_title = venue.get('ti')
            venue_address = venue.get('ad')
            venue_provider = venue.get('pr')
            venue_id = venue.get('id')
            venue_type = venue.get('ty')
            venue_details = []
            if venue_title:
                venue_details.append(f"Venue: {venue_title}")
            if venue_address:
                venue_details.append(f"Address: {venue_address}")
            if venue_provider:
                venue_details.append(f"Provider: {venue_provider}")
            if venue_id:
                venue_details.append(f"Venue ID: {venue_id}")
            if venue_type:
                venue_details.append(f"Venue Type: {venue_type}")


            # Differentiate based on presence of fields common in live locations vs static/venue
            # 'period' (bt) or 'heading' are good indicators of dynamic/live location
            if period_bt is not None or heading is not None:
                location_type_str = "Dynamic Location Update"
                if heading is not None:
                    details.append(f"Hdg: {heading}°")
                if accuracy is not None:
                    details.append(f"Acc: {accuracy}m")
                if period_bt is not None:
                    details.append(f"bt (liveBroadcastingTimeout): {period_bt}")
            else:
                location_type_str = "Static Location"
                if accuracy is not None:
                    details.append(f"Acc: {accuracy}m")
            details.extend(venue_details)

            text_for_report = f"{location_type_str}: {'; '.join(details)}"
            # No searchable_filename for these location dicts as they aren't separate files

        else:
            text_for_report = f"Media: Type {type(m).__name__}, content {str(m)[:100]}"

        if searchable_filename is None:
            identifiers = []
        elif isinstance(searchable_filename, list):
            identifiers = searchable_filename
        else:
            identifiers = [searchable_filename]
        return {'text_for_report': text_for_report, 'identifiers_for_file_search': identifiers}

    def process_message_for_report(idx, msg_data, con_param, peer_cache_param, media_cache_param,
                                   media_index_param):
        direction = 'Incoming' if MessageFlags.Incoming in msg_data['flags'] else 'Outgoing'
        ts = datetime.datetime.fromtimestamp(idx.timestamp, tz=datetime.timezone.utc)
        # idx.peerId is the chat/conversation the message belongs to (distinct from the sender).
        chat_str = peer_str(idx.peerId, con_param, peer_cache_param)
        chat_id = idx.peerId
        thread_id = msg_data.get('threadId')
        if thread_id is None:
            thread_id = ''
        author_id_str = (
            peer_str(msg_data['authorId'], con_param, peer_cache_param)
            if msg_data.get('authorId') else "N/A"
        )
        author_id_num = msg_data.get('authorId') or ''   # raw numeric sender user id (blank if absent)

        fwd_info = msg_data.get('fwd')
        forward_date_obj = ''
        forward_from_str = ''
        if fwd_info:
            forward_date_obj = datetime.datetime.fromtimestamp(fwd_info['date'], tz=datetime.timezone.utc)
            forward_from_str = (
                peer_str(fwd_info.get('author'), con_param, peer_cache_param)
                if fwd_info.get('author') else "N/A"
            )

        action_data_parts = []
        media_search_ids = []

        for m_emb in msg_data.get('embeddedMedia', []):
            if m_emb is UNREADABLE_MEDIA:
                action_data_parts.append('Embedded media could not be read')
                continue
            details = print_media_info(m_emb)
            action_data_parts.append(details['text_for_report'])
            media_search_ids.extend(details['identifiers_for_file_search'])

        for mref_id_tuple in msg_data.get("referencedMediaIds", []):
            m_ref = get_ref_media(mref_id_tuple[0], mref_id_tuple[1], con_param, media_cache_param, idx)
            if m_ref is UNREADABLE_MEDIA:
                action_data_parts.append(
                    f"Referenced media could not be read: ns={mref_id_tuple[0]}, "
                    f"id={mref_id_tuple[1]}"
                )
            elif m_ref:
                details = print_media_info(m_ref)
                action_data_parts.append(details['text_for_report'])
                media_search_ids.extend(details['identifiers_for_file_search'])
            else:
                action_data_parts.append(
                    f"Referenced media not found: ns={mref_id_tuple[0]}, "
                    f"id={mref_id_tuple[1]}"
                )

        media_item_ref_id = ''

        if media_search_ids:
            # media_index_param holds this account's media files only; it is
            # built once per account in the main loop.
            found_media_file_path = None
            partial_only = False
            for candidate in media_search_ids:
                path = media_index_param.get(candidate)
                if path and os.path.isfile(path):
                    found_media_file_path = path
                    break
            if not found_media_file_path:
                # The client keeps a resource under a name ending in _partial or
                # under the plain name (MediaBox.swift line 241 at Telegram-iOS
                # 6ad963e5). The row says when only the _partial one was found.
                for candidate in media_search_ids:
                    path = media_index_param.get(f'{candidate}_partial')
                    if path and os.path.isfile(path):
                        found_media_file_path = path
                        partial_only = True
                        break

            if found_media_file_path:
                media_item_ref_id = check_in_media(file_path=found_media_file_path)
                if partial_only:
                    action_data_parts.append('Only a _partial file was found for this media')

        if idx.namespace != CLOUD_NAMESPACE:
            name = MESSAGE_NAMESPACES.get(idx.namespace)
            action_data_parts.append(
                f'Message namespace: {idx.namespace}' + (f' ({name})' if name else '')
            )
        send_flags = [
            flag.name for flag in (MessageFlags.Unsent, MessageFlags.Failed, MessageFlags.Sending)
            if flag in msg_data['flags']
        ]
        if send_flags:
            action_data_parts.append(f"Message flags: {', '.join(send_flags)}")

        final_action_data_text = '; '.join(filter(None, action_data_parts))
        text_content = msg_data.get('text', '')

        return (
            ts, forward_date_obj, direction, author_id_str, chat_str,
            text_content, media_item_ref_id, chat_id, thread_id,
            author_id_num, final_action_data_text, forward_from_str
        )

    def read_intermediate_fwd_info(buf): # No changes needed here, uses buf directly
        infoFlags = FwdInfoFlags(buf.read_int8())
        if infoFlags == 0:
            return None

        authorId = buf.read_int64()
        date = buf.read_int32()

        sourceId = None
        if FwdInfoFlags.SourceId in infoFlags:
            sourceId = buf.read_int64()

        sourceMessagePeerId = None
        sourceMessageNamespace = None
        sourceMessageIdId = None
        if FwdInfoFlags.SourceMessage in infoFlags:
            sourceMessagePeerId = buf.read_int64()
            sourceMessageNamespace = buf.read_int32()
            sourceMessageIdId = buf.read_int32()

        signature = None
        if FwdInfoFlags.Signature in infoFlags:
            signature = buf.read_str()

        psaType = None
        if FwdInfoFlags.PsaType in infoFlags:
            psaType = buf.read_str()

        flags = None
        if FwdInfoFlags.Flags in infoFlags:
            flags = buf.read_int32()

        return {
            'author': authorId,
            'date': date,
            'srcId': sourceId,
            'srcMsgPeer': sourceMessagePeerId,
            'srcMsgNs': sourceMessageNamespace,
            'srcMsgId': sourceMessageIdId,
            'signature': signature,
            'psaType': psaType,
            'flags': flags,
        }

    # _con_param kept for signature symmetry; PostboxDecoder calls are self-contained.
    def read_intermediate_message(v: bytes, _con_param):
        buf = byteutil(io.BytesIO(v))
        typ = buf.read_int8()
        if typ != 0:
            # print(f'wtf, type not 0 but {typ}') # Keep prints for debugging if necessary
            return None

        # stableId = buf.read_uint32() # Not used
        # stableVer = buf.read_uint32() # Not used
        buf.read_uint32() # stableId
        buf.read_uint32() # stableVer

        dataFlags = MessageDataFlags(buf.read_uint8())

        # globallyUniqueId = None # Not used
        if MessageDataFlags.GloballyUniqueId in dataFlags:
            # globallyUniqueId = buf.read_int64()
            buf.read_int64()

        # globalTags = None # Not used
        if MessageDataFlags.GlobalTags in dataFlags:
            # globalTags = buf.read_uint32()
            buf.read_uint32()

        # groupingKey = None # Not used
        if MessageDataFlags.GroupingKey in dataFlags:
            # groupingKey = buf.read_int64()
            buf.read_int64()

        # groupInfoStableId = None # Not used
        if MessageDataFlags.GroupInfo in dataFlags:
            # groupInfoStableId = buf.read_uint32()
            buf.read_uint32()

        # localTagsVal = None # Not used
        if MessageDataFlags.LocalTags in dataFlags:
            # localTagsVal = buf.read_uint32()
            buf.read_uint32()

        threadId = None
        if MessageDataFlags.ThreadId in dataFlags:
            threadId = buf.read_int64()

        flags = MessageFlags(buf.read_uint32())
        tags = MessageTags(buf.read_uint32())

        fwd_info = read_intermediate_fwd_info(buf) # This function is self-contained

        authorId = None
        hasAuthorId = buf.read_int8()
        if hasAuthorId == 1:
            authorId = buf.read_int64()

        text = buf.read_str()

        attributesCount = buf.read_int32()
        attributes = [None]*attributesCount
        for i in range(attributesCount):
            # Pass con_param to PostboxDecoder if it needs it, assumed not for now
            attributes[i] = PostboxDecoder(buf.read_bytes()).decodeRootObject()

        embeddedMediaCount = buf.read_int32()
        embeddedMedia = [None]*embeddedMediaCount
        for i in range(embeddedMediaCount):
            # The entry is length-prefixed, so a failed decode leaves the message buffer in step.
            media_bytes = buf.read_bytes()
            try:
                embeddedMedia[i] = PostboxDecoder(media_bytes).decodeRootObject()
            except MEDIA_DECODE_ERRORS as err:
                logfunc(f'Telegram messages: embedded media entry {i} ({len(media_bytes)} bytes) '
                        f'could not be read ({error_name(err)}: {err})')
                embeddedMedia[i] = UNREADABLE_MEDIA

        referencedMediaIds = []
        referencedMediaIdsCount = buf.read_int32()
        for _ in range(referencedMediaIdsCount):
            idNamespace = buf.read_int32()
            idId = buf.read_int64()
            referencedMediaIds.append((idNamespace, idId))

        # leftover = buf.buf.read() # Not used
        # if leftover != b'':
        #     print('huh, y no empty', leftover)

        return {
            'flags': flags,
            'tags': tags,
            'authorId': authorId,
            'threadId': threadId,
            'fwd': fwd_info,
            'text': text,
            'referencedMediaIds': referencedMediaIds,
            'embeddedMedia': embeddedMedia,
            'attributes': attributes,
        }

    class PostboxDecoder: # This class and its methods appear self-contained, no con_param needed directly
        registry = {}

        @classmethod
        def registerDecoder(cls, t):
            cls.registry[murmur(t.__name__)] = t
            return t

        class ValueType(enum.Enum):
            Int32 = 0
            Int64 = 1
            Bool = 2
            Double = 3
            String = 4
            Object = 5
            Int32Array = 6
            Int64Array = 7
            ObjectArray = 8
            ObjectDictionary = 9
            Bytes = 10
            Nil = 11
            StringArray = 12
            BytesArray = 13

        def __init__(self, data):
            self.bio = byteutil(io.BytesIO(data), endian='<')
            self.size = len(data)

        def decodeRootObject(self):
            return self.decodeObjectForKey('_')

        def decodeObjectForKey(self, key):
            _, v = self.get(self.ValueType.Object, key)
            if v:
                return v
            return None # Explicitly return None if not found or value is None

        def get(self, valueType, key, decodeObjects=None):
            for k, t, v in self._iter_kv(decodeObjects=decodeObjects):
                if k != key:
                    pass
                elif valueType == None: # Typo? Should be valueType is None
                    return t, v
                elif t == valueType:
                    return t, v
                elif t == self.ValueType.Nil: # If value type is Nil, return it as None
                    return t, None # Ensure None is returned for Nil actual type
            return None, None

        def _iter_kv(self, decodeObjects=None, registry=None):
            self.bio.buf.seek(0, io.SEEK_SET)
            while True:
                pos = self.bio.buf.tell()
                if pos >= self.size:
                    break

                key = self.bio.read_short_str()
                valueType, value = self.readValue(decodeObjects=decodeObjects, registry=registry)
                yield key, valueType, value

        def _readObject(self, decode=None, registry=None): # Changed registry_param back to registry
            if decode is None:
                decode = True
            if registry is None:
                registry = self.registry

            typeHash = self.bio.read_int32()
            dataLen = self.bio.read_int32()
            data_bytes = self.bio.buf.read(dataLen)

            value = None
            if not decode:
                value = {'type': typeHash, 'data': data_bytes}
            elif typeHash in registry: # Changed registry_param to registry
                decoder = self.__class__(data_bytes)
                value = registry[typeHash](decoder) # Changed registry_param to registry
            else:
                decoder = self.__class__(data_bytes)
                value = {k: v for k, t, v in decoder._iter_kv()}  # pylint: disable=protected-access
                value['@type'] = typeHash

            return value

        def readValue(self, decodeObjects=None, registry=None):
            valueType = self.ValueType(self.bio.read_uint8())
            value = None

            objectArgs = {'decode': decodeObjects, 'registry': registry}

            if valueType == self.ValueType.Int32:
                value = self.bio.read_int32()
            elif valueType == self.ValueType.Int64:
                value = self.bio.read_int64()
            elif valueType == self.ValueType.Bool:
                value = self.bio.read_uint8() != 0
            elif valueType == self.ValueType.Double:
                value = self.bio.read_double()
            elif valueType == self.ValueType.String:
                value = self.bio.read_str()
            elif valueType == self.ValueType.Object:
                value = self._readObject(**objectArgs)
            elif valueType == self.ValueType.Int32Array:
                alen = self.bio.read_int32()
                value = [self.bio.read_int32() for _ in range(alen)]
            elif valueType == self.ValueType.Int64Array:
                alen = self.bio.read_int32()
                value = [self.bio.read_int64() for _ in range(alen)]
            elif valueType == self.ValueType.ObjectArray:
                alen = self.bio.read_int32()
                value = [self._readObject(**objectArgs) for _ in range(alen)]
            elif valueType == self.ValueType.ObjectDictionary:
                dlen = self.bio.read_int32()
                value = [
                    (self._readObject(**objectArgs), self._readObject(**objectArgs))
                    for _ in range(dlen)
                ]
            elif valueType == self.ValueType.Bytes:
                value = self.bio.read_bytes()
            elif valueType == self.ValueType.Nil:
                pass # Value remains None
            elif valueType == self.ValueType.StringArray:
                alen = self.bio.read_int32()
                value = [self.bio.read_str() for _ in range(alen)]
            elif valueType == self.ValueType.BytesArray:
                alen = self.bio.read_int32()
                value = [self.bio.read_bytes() for _ in range(alen)]
            else:
                raise ValueError(f'unknown value type: {valueType}')
            return valueType, value

    # Decodeable class and registered media types
    # These should also be self-contained and use the PostboxDecoder correctly.
    class Decodeable:
        FIELDS = {}   # subclasses override; declared so the base reference resolves
        def __init__(self, dec):
            for field, (key, typ) in self.FIELDS.items():
                _, val = dec.get(typ, key)
                setattr(self, field, val)

        def __repr__(self):
            return repr(self.__dict__)

    @PostboxDecoder.registerDecoder
    class TelegramMediaImage(Decodeable):
        FIELDS = {
            'imageId_raw': ('i', PostboxDecoder.ValueType.Bytes), # Renamed to avoid conflict
            'representations': ('r', PostboxDecoder.ValueType.ObjectArray),
            'videoRepresentations': ('vr', PostboxDecoder.ValueType.ObjectArray),
            'immediateThumbnailData': ('itd', PostboxDecoder.ValueType.Bytes),
            'reference': ('rf', PostboxDecoder.ValueType.Object),
            'partialReference': ('prf', PostboxDecoder.ValueType.Object),
            'flags': ('fl', PostboxDecoder.ValueType.Int32),
        }
        imageId_raw = None   # set per-instance by Decodeable.__init__ from FIELDS

        def __init__(self, dec):
            super().__init__(dec)
            if self.imageId_raw and len(self.imageId_raw) >= 12:
                bio = byteutil(io.BytesIO(self.imageId_raw))
                self.imageId = (bio.read_int32(), bio.read_int64())
            else:
                self.imageId = (None, None) # Default if raw bytes are missing or short
                if self.imageId_raw:
                    logfunc(f'TelegramMediaImage: short media ID '
                            f'({len(self.imageId_raw)} bytes); using unknown ID')

        @property
        def mediaId(self):
            return self.imageId

    @PostboxDecoder.registerDecoder
    class TelegramMediaImageRepresentation(Decodeable):
        FIELDS = {
            'width': ('dx', PostboxDecoder.ValueType.Int32),
            'height': ('dy', PostboxDecoder.ValueType.Int32),
            'resource': ('r', PostboxDecoder.ValueType.Object),
            'progressiveSizes': ('ps', PostboxDecoder.ValueType.Int32Array),
        }

    @PostboxDecoder.registerDecoder
    class CloudPhotoSizeMediaResource(Decodeable):
        FIELDS = {
            'datacenterId': ('d', PostboxDecoder.ValueType.Int32),
            'photoId': ('i', PostboxDecoder.ValueType.Int64),
            'accessHash': ('h', PostboxDecoder.ValueType.Int64),
            'sizeSpec': ('s', PostboxDecoder.ValueType.String),
            'size': ('n', PostboxDecoder.ValueType.Int32),
            'fileReference': ('fr', PostboxDecoder.ValueType.Bytes)
        }

        @property
        def uniqueId(self):
            dc_id = getattr(self, 'datacenterId', 'unk_dc')
            ph_id = getattr(self, 'photoId', 'unk_photoid')
            sz_spec = getattr(self, 'sizeSpec', 'unk_spec')
            return f"telegram-cloud-photo-size-{dc_id}-{ph_id}-{sz_spec}"

    @PostboxDecoder.registerDecoder
    class CloudDocumentMediaResource(Decodeable):
        FIELDS = {
            'datacenterId': ('d', PostboxDecoder.ValueType.Int32),
            'fileId': ('f', PostboxDecoder.ValueType.Int64),
            'accessHash': ('a', PostboxDecoder.ValueType.Int64),
            'size': ('n', PostboxDecoder.ValueType.Int32), # Original field was 'n', not 'z'
            'fileReference': ('fr', PostboxDecoder.ValueType.Bytes),
            'fileName': ('fn', PostboxDecoder.ValueType.String)
        }

        @property
        def uniqueId(self):
            dc_id = getattr(self, 'datacenterId', 'unk_dc')
            f_id = getattr(self, 'fileId', 'unk_fileid')
            return f"telegram-cloud-document-{dc_id}-{f_id}"

    @PostboxDecoder.registerDecoder
    class TelegramMediaFile(Decodeable):
        FIELDS = {
            'fileId_raw': ('i', PostboxDecoder.ValueType.Bytes), # Renamed to avoid conflict
            'partialReference': ('prf', PostboxDecoder.ValueType.Object),
            'resource': ('r', PostboxDecoder.ValueType.Object),
            'previewRepresentations': ('pr', PostboxDecoder.ValueType.ObjectArray),
            # Was 'videoThumbnails' in original, not 'vt'.
            'videoThumbnails': ('vr', PostboxDecoder.ValueType.ObjectArray),
            'immediateThumbnailData': ('itd', PostboxDecoder.ValueType.Bytes),
            'mimeType': ('mt', PostboxDecoder.ValueType.String),
            'size': ('s', PostboxDecoder.ValueType.Int32),
            'attributes': ('at', PostboxDecoder.ValueType.ObjectArray)
        }
        fileId_raw = None   # set per-instance by Decodeable.__init__ from FIELDS

        def __init__(self, dec):
            super().__init__(dec)
            if self.fileId_raw and len(self.fileId_raw) >= 12:
                bio = byteutil(io.BytesIO(self.fileId_raw))
                self.fileId = (bio.read_int32(), bio.read_int64())
            else:
                self.fileId = (None, None)
                if self.fileId_raw:
                    logfunc(f'TelegramMediaFile: short media ID '
                            f'({len(self.fileId_raw)} bytes); using unknown ID')

        @property
        def mediaId(self):
            return self.fileId

    @PostboxDecoder.registerDecoder
    class TelegramMediaWebpage(Decodeable):
        FIELDS = {
            'webpageId_raw': ('i', PostboxDecoder.ValueType.Bytes), # Renamed
            'pendingUrl': ('pendingUrl', PostboxDecoder.ValueType.String),
            'url': ('u', PostboxDecoder.ValueType.String),
            # Add fields such as content, author, title, description, photo,
            # or embedUrl if needed from the original schema.
            # For now, keeping it simple based on original FIELDS provided in context.
        }
        webpageId_raw = None   # set per-instance by Decodeable.__init__ from FIELDS

        def __init__(self, dec):
            super().__init__(dec)
            if self.webpageId_raw and len(self.webpageId_raw) >= 12:
                bio = byteutil(io.BytesIO(self.webpageId_raw))
                self.webpageId = (bio.read_int32(), bio.read_int64())
            else:
                self.webpageId = (None, None)
                if self.webpageId_raw:
                    logfunc(f'TelegramMediaWebpage: short media ID '
                            f'({len(self.webpageId_raw)} bytes); using unknown ID')

        @property
        def mediaId(self):
            return self.webpageId

    @PostboxDecoder.registerDecoder
    class TelegramMediaAction:
        class Type(enum.Enum):
            unknown = 0; groupCreated = 1; addedMembers = 2; removedMembers = 3
            photoUpdated = 4; titleUpdated = 5; pinnedMessageUpdated = 6
            joinedByLink = 7; channelMigratedFromGroup = 8; groupMigratedToChannel = 9
            historyCleared = 10; historyScreenshot = 11; messageAutoremoveTimeoutUpdated = 12
            gameScore = 13; phoneCall = 14; paymentSent = 15; customText = 16
            botDomainAccessGranted = 17; botSentSecureValues = 18; peerJoined = 19
            phoneNumberRequest = 20; geoProximityReached = 21; groupPhoneCall = 22
            inviteToGroupPhoneCall = 23; setChatTheme = 24; joinedByRequest = 25
            webViewData = 26; giftPremium = 27; topicCreated = 28; topicEdited = 29
            suggestedProfilePhoto = 30; attachMenuBotAllowed = 31; requestedPeer = 32
            setChatWallpaper = 33; setSameChatWallpaper = 34; botAppAccessGranted = 35
            giftCode = 36; giveawayLaunched = 37; joinedChannel = 38; giveawayResults = 39
            boostsApplied = 40; paymentRefunded = 41; giftStars = 42; prizeStars = 43; starGift = 44
            starGiftUnique = 45; paidMessagesRefunded = 46; paidMessagesPriceEdited = 47
            conferenceCall = 48; todoCompletions = 49; todoAppendTasks = 50
            suggestedPostApprovalStatus = 51; giftTon = 52; suggestedPostSuccess = 53
            suggestedPostRefund = 54; suggestedBirthday = 55; starGiftPurchaseOffer = 56
            starGiftPurchaseOfferDeclined = 57; groupCreatorChange = 59
            copyProtectionToggle = 60; copyProtectionRequest = 61; managedBotCreated = 62
            pollOptionAppended = 63; pollOptionDeleted = 64; communityChanged = 65

        def __init__(self, dec):
            raw = {k: v for k, t, v in dec._iter_kv()} # Get all key-value pairs
            raw_value = raw.get('_rawValue', 0) # Safely get _rawValue
            try:
                self.type = self.Type(raw_value)
            except ValueError:
                # Unknown action types default to unknown.
                self.type = self.Type.unknown # Default to unknown if value is not in enum
            # Remove _rawValue if it exists, so it's not part of payload
            if '_rawValue' in raw:
                del raw['_rawValue']
            self.payload = raw # Store the rest of the decoded fields as payload

        # Payload field names as stored, mapped to what the client calls them.
        FIELD_LABELS = {
            'i': 'id', 'd': 'duration (seconds)', 'dr': 'discard reason',
            'vc': 'video call', 't': 'timeout (seconds)', 'src': 'set by',
            's': 'score', 'dst': 'distance (metres)', 'fromId': 'from',
            'toId': 'to', 'cid': 'call id', 'dur': 'duration (seconds)',
            'part': 'other participants', 'ta': 'total amount',
            'callId': 'call id', 'duration': 'duration (seconds)',
            'peerIds': 'members', 'inviter': 'inviter', 'title': 'title',
            'text': 'text', 'currency': 'currency', 'amount': 'amount',
            'botId': 'bot id', 'newValue': 'new value',
            'previousValue': 'previous value', 'birthday': 'birthday',
        }
        # PhoneCallDiscardReason, as an Int32 in the 'dr' field.
        DISCARD_REASONS = {0: 'missed', 1: 'disconnected', 2: 'hung up', 3: 'busy'}

        @staticmethod
        def _format_value(value):
            """Keep the column readable: summarise nested objects and blobs."""
            if isinstance(value, bytes):
                return f'<{len(value)} bytes>'
            if isinstance(value, list):
                if value and all(isinstance(item, int) for item in value):
                    return ', '.join(str(item) for item in value)
                return '<present>'
            if not isinstance(value, (str, int, float, bool)):
                # A decoded media object or similar; its full dump is not
                # useful in this column and the media columns carry the detail.
                return '<present>'
            text = str(value)
            return text if len(text) <= 120 else text[:120] + '…'

        def __repr__(self):
            parts = []
            for key, value in self.payload.items():
                if value is None or value == '' or value == [] or value == {}:
                    continue
                if key == 'dr':
                    value = self.DISCARD_REASONS.get(value, value)
                elif key == 'vc':
                    if not value:
                        continue
                    value = 'yes'
                label = self.FIELD_LABELS.get(key, key)
                parts.append(f"{label}={self._format_value(value)}")
            payload_repr = ', '.join(parts)
            return f"<{self.type.name} ({payload_repr if payload_repr else 'No payload'})>"


    # Main processing loop for database files
    for file_found_single_path in context.get_files_found():
        file_found_single_path = str(file_found_single_path)

        # Anchor on the media directory itself. A bare 'media' substring test
        # also excluded the account database whenever the case or output path
        # happened to contain the word, which silently produced no messages.
        normalized_db_path = file_found_single_path.replace('\\', '/')
        if (normalized_db_path.endswith('db_sqlite')
                and '/postbox/media/' not in normalized_db_path):
            report_file_path = file_found_single_path
            account_root = normalized_db_path.rsplit('/postbox/db/', 1)[0]
            account_match = re.search(r'/account-(\d+)$', account_root)
            account_id = account_match.group(1) if account_match else ''
            peer_cache_global = {}
            media_cache_global = {}
            media_index_global = {}   # this account's media file basename -> full path
            media_prefix = account_root + '/postbox/media/'
            for f_path_item in context.get_files_found():
                current_f_path_str = str(f_path_item)
                normalized_f_path = current_f_path_str.replace('\\', '/')
                if normalized_f_path.startswith(media_prefix):
                    media_index_global[normalized_f_path.rsplit('/', 1)[-1]] = \
                        current_f_path_str

            db_connection = None
            try:
                db_connection = open_sqlite_db_readonly(report_file_path)
                source_paths.append(report_file_path)

                if not db_connection.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' "
                                             "AND name = 't7'").fetchone():
                    logfunc(f'Telegram messages: account {account_id} has no message table (t7)')
                    continue

                # Iterate over all messages using the helper
                for idx, msg_content in get_all_messages(db_connection):
                    if msg_content: # Ensure msg_content is not None
                        processed_row = process_message_for_report(
                            idx, msg_content, db_connection,
                            peer_cache_global, media_cache_global,
                            media_index_global
                        )
                        data_list.append(processed_row + (account_id,))

            except sqlite3.Error as err:
                logfunc(f'Telegram messages: error reading {report_file_path}: {err}')
            finally:
                if db_connection:
                    db_connection.close()

    source_path = '\n'.join(dict.fromkeys(source_paths))
    return data_headers, data_list, source_path
