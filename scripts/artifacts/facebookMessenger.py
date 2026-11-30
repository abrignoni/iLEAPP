__artifacts_v2__ = {
    "facebookMessengerCalls": {
        "name": "Facebook Messenger - Calls",
        "description": "Call events from the Facebook Messenger msys mailbox, with the recorded time, the "
        "name and id of the sender recorded on the row and the call type and duration text as "
        "stored.",
        "author": "@stark4n6",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-09-17",
        "requirements": "none",
        "category": "Messaging",
        "notes": "A row is a thread_messages record whose attachment title_text contains the text "
        "'call'; a call whose title is worded otherwise, or in another language, is not reported "
        "here. Call Type and Call Duration/Subtitle are that attachment's title_text and "
        "subtitle_text as stored. A row whose timestamp_ms is not above 0 carries that stored "
        "number in the Timestamp column. "
        "Read from both containers that hold Messenger's msys mailbox: lightspeed-userDatabases in the "
        "shared app group group.com.facebook.Messenger, and cask/<account "
        "id>/FBMessagingMailboxCaskStore/<n>/fb-msys-<account id>.db in the shared app group "
        "group.com.facebook.Facebook. Both group identifiers were read from those groups' own container "
        "metadata on the tested images. Records identical in every reported value are merged into one row "
        "whose Source File cell lists each file they were found in; records differing in any value are "
        "reported separately, so one held in both copies can still appear twice when a value differs "
        "between them. Of the corpora run, the 2 that report call rows (hickman_ios15 and iphone11_ios17) "
        "hold the lightspeed copy only, so which value differs between the copies is not established for "
        "this artifact. Of the 25 registered corpora run, 4 carry the Facebook app's copy and no "
        "lightspeed copy, and 2 of those 4 (hexordia_ios1651, iphone12_ios18) have no Messenger app "
        "bundle on the image at all.",
        "paths": (
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 20 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 0 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
        },
    },
    "facebookMessengerChats": {
        "name": "Facebook Messenger - Chats",
        "description": "Messages from the thread_messages view of the Facebook Messenger msys mailbox, with "
        "sender, text, attachment name and size, the thread id, and a direction that reads Sent "
        "when the row's sender id equals the facebook_user_id in _user_info and Received "
        "otherwise.",
        "author": "@stark4n6",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-09-17",
        "requirements": "none",
        "category": "Messaging",
        "notes": "A message with more than one attachment or attachment item gives one row per "
        "combination; rows whose attachment item title contains 'call' are left out. "
        "Read from both containers that hold Messenger's msys mailbox: lightspeed-userDatabases in the "
        "shared app group group.com.facebook.Messenger, and cask/<account "
        "id>/FBMessagingMailboxCaskStore/<n>/fb-msys-<account id>.db in the shared app group "
        "group.com.facebook.Facebook. Both group identifiers were read from those groups' own container "
        "metadata on the tested images. Records identical in every reported value are merged into one row "
        "whose Source File cell lists each file they were found in; records differing in any value are "
        "reported separately, so one held in both copies can still appear twice when a value differs "
        "between them. Of the 5 corpora that report rows, 1 carries both copies (abe_ios16): 23 of its 25 "
        "rows were merged and the one pair reported separately holds a different Message in each copy. Of "
        "the 25 registered corpora run, 4 carry the Facebook app's copy and no lightspeed copy, and 2 of "
        "those 4 (hexordia_ios1651, iphone12_ios18) have no Messenger app bundle on the image at all.",
        "paths": (
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 25 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 13 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 17 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 10 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 90 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 0 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender Name",
            },
        },
    },
    "facebook_messenger_client_chats": {
        "name": "Facebook Messenger - Client Messages",
        "description": "Messages from the client_messages table of the Facebook Messenger msys mailbox, with "
        "direction, sender, the message text and the attachment image where the media bank file the "
        "store records for it is present in the same container.",
        "author": "Sukochev",
        "creation_date": "2026-06-24",
        "last_update_date": "2026-11-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "All 127 client_messages rows across the 11 msys stores measured sit on a thread whose "
        "client_threads.transport_key is AdvancedCrypto, and all 20 of those threads carry Messenger's "
        "own end-to-end encryption notice as a message; where a row carries text, that text is held in "
        "this table unencrypted. Timestamp is read from client_messages.display_ts_ms, which all 22 msys "
        "stores carrying the table declare NOT NULL, so the column cannot hold a null. Timestamp is "
        "read as a Unix time in UTC; the epoch has no cited source, and the column name gives the "
        "unit. On all 11 stores with rows, authoritative_ts_ms equals display_ts_ms on every "
        "row where display_ts_ms is positive (93 of 127), and no row holds a positive authoritative_ts_ms "
        "with a non-positive display_ts_ms, so either column gives the same Timestamp on these corpora. "
        "Between the two copies the time can differ in precision: on hc_ios18_7, 3 of the 5 timed cask "
        "rows hold a whole second where the lightspeed copy holds a time in the same second with "
        "milliseconds, and authoritative_ts_ms differs the same way. For merging, a whole-second time "
        "matches a time in the same whole second counted down. All 3 millisecond parts seen are under "
        "500, so whether the whole-second copy truncates or rounds is not established; a rounded time "
        "would not merge and the record would be reported once per copy. Two different times match "
        "only when one is a whole second and the other falls in that second; two times that both "
        "carry milliseconds and differ never match. Timestamp is reported to the whole second, so the "
        "merged row shows the same Timestamp from either copy. The other 10 timed rows that merge on these "
        "corpora hold equal times in both copies. "
        "Two sentinel values occur, the signed 64-bit minimum and that value plus one, and on all 34 rows "
        "carrying either the value equals that row's own primary_sort_key. No time for those rows is "
        "recorded elsewhere in the table: authoritative_ts_ms is null on 30 of the 34 and holds the same "
        "sentinel on the other 4, and every other time-valued or ordering column on those rows is null, "
        "the same sentinel, or -1. Neither value is an instant and what each one marks is not "
        "established, so those rows are reported with no Timestamp; the query orders on display_ts_ms, so "
        "they lead the rows read from each file. 20 of the 34 hold the minimum, carry no text and a "
        "message_content_type of 4, and 14 hold the minimum plus one and carry Messenger's end-to-end "
        "encryption notice as their text. Read from both containers that hold Messenger's msys mailbox: "
        "lightspeed-userDatabases in the shared app group group.com.facebook.Messenger, and cask/+<account "
        "id>/FBMessagingMailboxCaskStore/<n>/fb-msys-<account id>.db in the shared app group "
        "group.com.facebook.Facebook. Both group identifiers were read from those groups' own container "
        "metadata on the tested images. "
        "Thread Participant IDs is the Facebook user ids of the thread's client_participants rows, mapped "
        "through fb_transport_contacts the same way as the sender (described below) and sorted as text. "
        "client_threads.pk is not used: all 22 stores declare it an AUTOINCREMENT primary key, so each "
        "copy assigns its own and one conversation carries a different pk in each. On the 11 stores with "
        "rows every thread that holds a message has client_participants rows, every participant has a "
        "mapping row, and no two threads in one store share a participant list. Two threads with the same "
        "participants would share a value; none occur on these corpora. A thread with no "
        "client_participants rows, or a store with no client_participants table, would read 'no participants recorded, client thread pk' and its "
        "local pk, and its rows are never merged with another file's; no such thread occurs on these "
        "corpora. "
        "A record held in both copies of one account (the account id read from the file name, <id>.db or "
        "fb-msys-<id>.db) is reported once, with every file it was found in listed in its Source File "
        "cell. A row merges only with a row from a different file, one row from each file at most, so "
        "two identical rows read from one file are both kept. A blank Image or Attachment Persisted "
        "Path in one copy does not keep rows apart, because the store key that records the path can be "
        "held in one copy and not the other, and both values are taken together from the copy that has "
        "them; two different values keep rows apart. A hash link is made only for the lightspeed copy, "
        "so an image found that way is also blank in the cask copy. No corpus here has a store key in both copies. "
        "Local Send Timestamp and Attachment MIME Type do not decide a merge "
        "either when one copy leaves them blank, but two different values keep rows apart. Records "
        "differing in any other value are reported separately, except a Timestamp that differs only "
        "as described above. On the "
        "four corpora that carry both copies with rows, 23 rows merged: 5 on dexter_ios18 and 9 on "
        "otto_ios17, where every lightspeed row found a partner in the cask copy, 7 on hc_ios18_7, "
        "where every cask row found a partner among the 10 lightspeed rows, and 2 on hc_ios27, where "
        "both cask rows found a partner among the 11 lightspeed rows. 13 of the 23 carry a "
        "Timestamp; the other 10 are rows reported with no Timestamp as described above, which merge "
        "when they match in every reported value. One of the hc_ios18_7 rows is a GIF attachment whose "
        "store key is held only in the lightspeed copy. Of the 28 registered corpora run, 4 carry the "
        "Facebook app's copy and no lightspeed copy, and 2 of those 4 (hexordia_ios1651, iphone12_ios18) "
        "have no Messenger app bundle on the image at all. "
        "Message Direction, Sender Name and Sender ID are resolved through fb_transport_contacts. "
        "Message Direction reads Sent when the resolved sender id equals "
        "_user_info.facebook_user_id and Received otherwise. All 11 msys stores with "
        "client_messages rows declare sender_contact_pk a foreign key to client_contacts (pk), so "
        "it holds a client contact key, while contacts.id and _user_info.facebook_user_id hold "
        "Facebook user ids; fb_transport_contacts maps between the two. This is the store's own "
        "resolution path: its armadillo_participants view reaches a client participant's contact "
        "row through fb_unified_contacts, which on 10 of the 11 stores is contacts INNER JOIN "
        "fb_transport_contacts ON contacts.id = fb_transport_contacts.server_contact_id, and on "
        "the eleventh (hickman_ios15, Messenger 405.0) joins that same table through an intermediate "
        "fb_client_contacts view. All 11 carry a UNIQUE index on "
        "fb_transport_contacts.client_contact_pk, so the join cannot multiply rows. On 7 of the 11 "
        "the mapping is an identity map, every client contact key equal to the Facebook user id it "
        "maps to, so a client contact key on those stores reads like a Facebook user id; on the "
        "other 4 no client contact key equals the Facebook user id it maps to. Measured on the 7 registered corpora that report rows "
        "(dexter_ios18, hc_ios18_7, hc_ios26, hc_ios27, hickman_ios15, iphone11_ios17, otto_ios17), "
        "104 rows in all: a sender name and a sender id are reported on 104 of 104 rows, and 67 of "
        "104 are Sent. Sender Name carries the suffix (Local User) on Sent rows; the suffix is added by this "
        "artifact. The mapping was cross-checked against the store's own server-side records: for each "
        "of the 15 mi_act_mapping_table rows across the 11 stores (10 conversations, 5 of them held in "
        "two copies), the Facebook user ids fb_transport_contacts gives the mapped client thread's "
        "client_participants equal the contact ids the participants table holds for the mapped "
        "server thread, 15 of 15 with no disagreement. "
        "Where a store carries no fb_transport_contacts table, or no mapping row for a sender or "
        "participant, the raw client contact key is used as the Facebook user id, and Sender ID and "
        "Sender Name are then filled only if a contacts row has that id; neither branch is "
        "exercised by these corpora, where all 11 stores carry the table and every sender and "
        "participant has a mapping row. Attachment Name is read from client_attachments.filename and is "
        "blank on every row reported. The column is present in the schema of all 22 msys stores carrying "
        "a client_messages table, the 11 with rows included, and it holds no value on any of their 25 "
        "client_attachments records. On the 16 stores of the corpora other than hc_ios17_2, hc_ios27 and "
        "wilkerson_iphone16_ios26 no other name for these attachments is recorded either: across every "
        "table of those 16 stores, 67 columns hold a value shaped like a file name, and each one holds "
        "a remote address, an app asset name, or the persisted path described next. The six stores "
        "of those three corpora were not searched that way. "
        "Attachment Persisted Path is client_attachment_store_keys.persisted_path for the attachment, "
        "matched by its attachment_pk: the key whose content_token is the attachment's own content_token, "
        "else the one matching its preview_content_token, else its first key. Where the preferred "
        "path's file is not present, the next recorded path whose file is present is shown with its "
        "image. Where no recorded path's file is present, or the row is read from the cask copy, the "
        "preferred path is shown with no image. The fallback is not exercised by the seven corpora that "
        "report rows, where every recorded path's file is present. On iphone11_ios17 two "
        "attachments hold only a preview key, so their row shows the preview, and a third "
        "attachment's own content key records a path named prev., so 3 of the 6 rows there show a "
        "prev. file. The path starts at "
        "media_bank/ and is relative to the lightspeed-TAMStorage folder beside "
        "lightspeed-userDatabases, and Image is the file at that path under the folder that holds the "
        "lightspeed-userDatabases folder the row was read from; a file of the same name in another "
        "container is never linked. None of the 6 cask stores on the seven corpora that report rows "
        "holds a client_attachment_store_keys row, and on those seven corpora no file under "
        "lightspeed-TAMStorage/media_bank was found in the Facebook app group, so an image is linked only for rows read from the lightspeed copy. Of "
        "the 104 rows, 9 carry a persisted path and all 9 show the image (1 on hc_ios18_7, the GIF; "
        "2 on hickman_ios15; 6 on iphone11_ios17). "
        "Where an attachment has no store key that records a path, the image is found instead through "
        "a plaintext_hash the store records for it: in client_attachments.metadata_v2, a JSON object "
        "whose entries each carry a plaintext_hash in standard base64, or in "
        "advanced_crypto_transport_attachments.plaintext_hash, on rows that name the attachment in "
        "client_attachment_pk, which all four stores with a media bank declare a foreign key to "
        "client_attachments (pk). An attachment can have more than one such row (one per "
        "content_type, up to 2 seen), and every row's hash is used. plaintext_hash is a BLOB that "
        "holds 32 bytes on all 20 rows of those four stores; a value of another type or size is "
        "not used. The "
        "file used is a media bank file named att. or prev., that hash in URL-safe base64 "
        "without padding, and an extension, under the account folder of the store's own account in "
        "the same container, an att. file before a prev. one. Attachment Persisted Path is then "
        "left blank, because no store key records a path. Only a file named exactly that way is linked. "
        "On hc_ios27 three files add an attachment pk and # before att., two of them also starting "
        "disk-block-file-; each holds 131,072 bytes and carries the hash recorded for a video attachment "
        "of 40,640,840 bytes, and none is shown as a message's media. This link is "
        "exercised on two corpora. On hc_ios27 client_attachment_store_keys is empty and 3 of the 5 "
        "attachments carry a plaintext_hash, the same values in metadata_v2 and in the transport "
        "table: 3 of its 11 rows show an image found this way (a GIF, "
        "the prev. file of a JPEG attachment and the prev. file of the video), and the WebP "
        "attachment shows none because its metadata_v2 holds an empty object and it has no "
        "transport row. On hc_ios18_7 1 row shows the prev. file of a JPEG attachment that has no "
        "store key and a null metadata_v2, found through the transport table; no att. file for it is "
        "in the media bank. metadata_v2 is absent "
        "from the hickman_ios15 and iphone11_ios17 stores and null on every hc_ios18_7 attachment. "
        "On the 9 attachments that have both a store key and a transport hash naming a media bank "
        "file (1 on hc_ios18_7, 2 on hickman_ios15, 6 on iphone11_ios17), the files the hash names "
        "are the files the store keys name. The last component of the path is the media bank's "
        "own name for the stored copy, att. or prev. followed by the value the app's own sidecar labels "
        "the plaintext hash and an extension, on all 14 recorded paths. On 15 of the 18 media bank files "
        "named that way across the four corpora with a media bank that value equals the base64url SHA-256 of the stored bytes, so the path names "
        "the stored copy rather than the file as it was sent, and it is not repeated here as a name. "
        "Every media bank file, linked or not, is listed in Facebook Messenger - Media Bank. The per-attachment sidecars and message records the app "
        "keeps in the same TAMStorage folder as the media bank were read as well, 65 records "
        "across 5 corpora carrying 79 distinct field names between them, and none of those fields "
        "is a file name. 15 of the 25 attachment records carry a mime type, 14 an image type and 1 video/mp4 (on "
        "hc_ios27), and the other 10 record none. "
        "Attachment MIME Type is client_attachments.mime_type as stored. Attachment-Image reads Yes "
        "when message_content_type is 2; that reading has no cited source. On these corpora 13 rows "
        "carry a mime type, all 13 read Yes, and every row that reads Yes carries one. One of the 13 is the "
        "video/mp4 attachment on hc_ios27, so Yes does not establish that the attachment is an image. "
        "Local Send Timestamp is client_messages.local_send_ts_ms where it is positive, read as a Unix "
        "time in UTC; the epoch has no cited source, and the column name gives the unit. The column is absent from the hickman_ios15 store "
        "(Messenger 405.0) and from one otto_ios17 cask store with no rows. It is set on 13 of the 104 "
        "rows, all read from the lightspeed copy and all Sent, and on all 13 it equals Timestamp, so "
        "whether it ever differs from Timestamp is not established here. On dexter_ios18, hc_ios26 "
        "and otto_ios17 no reported row carries an attachment, so Image, Attachment-Image, Attachment "
        "MIME Type, Attachment Size and Attachment Persisted Path have no value on any of their rows; "
        "Local Send Timestamp has no value on any row of dexter_ios18, hc_ios26, hc_ios27 and "
        "hickman_ios15; and "
        "on dexter_ios18 "
        "Timestamp is filled on 4 of 12 rows because the other 8 carry a sentinel. On hc_ios18_7, hc_ios27 "
        "and hickman_ios15 each store holds one conversation, so Thread Participant IDs holds one value "
        "on every row.",
        "paths": (
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
            "*/lightspeed-TAMStorage/media_bank/AdvancedCrypto/*/persistent/*",
        ),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 12 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 10 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 2 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hc_ios27": "iOS 27.2 | Messenger 586.0.0 | 11 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 12 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 44 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 13 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Messenger 582.0.0 | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread Participant IDs",
                "textColumn": "Message",
                "directionColumn": "Message Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender Name",
                "mediaColumn": "Image",
            },
        },
    },
    "facebook_messenger_deleted_messages": {
        "name": "Facebook Messenger - Deleted Messages (reverb_db)",
        "description": "Rows of the local_message_persistence_store_deleted_messages table in reverb_db, "
        "read from the Messenger and Facebook app groups: the message time and the deletion time each "
        "row records, the account id from the file name, and the thread id and offline threading ids "
        "as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Reads local_message_persistence_store_deleted_messages from reverb_db_<id>.db in "
        "lightspeed-userDatabases, in the app group group.com.facebook.Messenger, and in a subfolder of "
        "cask/+<id>/FBMessagingMailboxCaskStore (named 2 on these images), in the app group "
        "group.com.facebook.Facebook on every "
        "image listed in sample_data that holds one, as each app group's container metadata names it. "
        "The reverb_db in the messagingMailbox folder of group.com.burbn.instagram is not read. One row "
        "per record. The table name is the only source for calling these deleted messages, and what "
        "action writes a row is not established. On the images listed in sample_data the table has no "
        "column named for message text. deleted_message_payload and deletion_message_payload are not "
        "decoded. The SQLite length() of each is reported, which is a byte count for a BLOB value. "
        "deleted_message_payload was NULL on all 3 records and deletion_message_payload on 2 of them, "
        "the hc_ios18_7 records, in both copies; on the iphone11_ios17 record it held 133 bytes, which the vendored blackboxprotobuf decodes "
        "as protobuf without a schema. "
        "Among that payload's values are ones equal to the row's deletion_offline_threading_id, "
        "deletion_timestamp_ms and offline_threading_id, to the Account ID, "
        "and to the thread_id followed by @msgr; no field meaning is sourced. That record is held only "
        "in the -wal file, so a read without the WAL finds none. Deletion Timestamp and Message "
        "Timestamp convert deletion_timestamp_ms and message_timestamp_ms as Unix milliseconds, shown "
        "to the second, and a NULL, zero or negative value is shown blank. message_timestamp_ms in "
        "reverb_db's live local_message_persistence_store table, a different table from the one read "
        "here, equalled client_messages.authoritative_ts_ms in the mailbox database beside it on 24 of "
        "27 rows joined through advanced_crypto_transport_messages, across 5 files on 4 images; on the "
        "other 3, all in the hc_ios18_7 Facebook copy, authoritative_ts_ms was a whole second and the "
        "reverb_db time fell within that second. On all 3 records of the deleted messages table "
        "deletion_timestamp_ms was later than message_timestamp_ms, and on the iphone11_ios17 record "
        "the payload held a value equal to deletion_timestamp_ms. Account ID is the number in the "
        "reverb_db_<id>.db file name; it equalled _user_info.facebook_user_id of the mailbox database "
        "beside it on 10 of 10 files on these images. Thread ID, the offline threading ids, Top-level "
        "Offline Threading ID, Supplemental Key and Local Only (as stored) are reported as stored, and a "
        "NULL is shown blank; what each identifies is not established. Thread ID equalled the Account "
        "ID on both hc_ios18_7 records and differed from it on the iphone11_ios17 record. "
        "Top-level Offline Threading ID and Supplemental Key were blank on every record read, and "
        "iphone11_ios17 and otto_ios17 have no supplemental_key column. A record read from two files of "
        "one account with every reported value equal is reported once with both files in Source "
        "File. A time matches when it is equal, or when one copy holds a whole second and the other a "
        "time within that second. No record on these images differed between copies in either time. "
        "Two identical rows of one file are both kept. On hc_ios18_7 each of the 2 records was in both the Messenger and the Facebook copy, "
        "with equal values, and is reported once.",
        "paths": (
            "*/lightspeed-userDatabases/reverb_db_*.db*",
            "*/FBMessagingMailboxCaskStore/*/reverb_db_*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "trash-2",
        "sample_data": {
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 2 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 1 row",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Messenger 582.0.0 | 0 rows",
        },
    },
    "facebook_messenger_media_bank": {
        "name": "Facebook Messenger - Media Bank",
        "description": "The files in Messenger's lightspeed-TAMStorage media bank, one row each, with the "
        "attachment and message a recorded store value links it to, and whether the hash in its "
        "file name is the SHA-256 of its bytes.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file under lightspeed-TAMStorage/media_bank, the folder beside "
        "lightspeed-userDatabases in the shared app group group.com.facebook.Messenger. A file "
        "linked to more than one attachment would get one row for each; none is on these corpora, "
        "where 23 files give 23 rows (3 on hc_ios18_7, 7 on hc_ios27, 4 on hickman_ios15 and 9 on "
        "iphone11_ios17), every one under media_bank/AdvancedCrypto/<account id>/persistent/. "
        "Account ID is that account folder. Media is the file as stored, File Name its name and "
        "File Size its size in bytes. "
        "A file is linked to a client_attachments record only by a value the lightspeed store in "
        "the same container records, and Linked By names it: store key persisted_path when a "
        "client_attachment_store_keys row records the file's path under lightspeed-TAMStorage, and "
        "metadata_v2 plaintext_hash when the hash in the file name equals a plaintext_hash recorded "
        "in that attachment's client_attachments.metadata_v2, after converting the recorded "
        "standard base64 to URL-safe base64 without padding, and "
        "advanced_crypto_transport_attachments plaintext_hash when it equals the 32-byte "
        "plaintext_hash BLOB of an advanced_crypto_transport_attachments row whose "
        "client_attachment_pk is that attachment, encoded as URL-safe base64 without padding. Several bases are joined "
        "with '; '. A hash link is made only from the "
        "store whose account id, read from its file name, equals the file's account folder. The "
        "Facebook app's cask copy of the mailbox is in another container and is never read here. "
        "On these corpora 21 of the 23 files are linked: 14 by a store key and the transport hash "
        "(1 on hc_ios18_7, 4 on hickman_ios15, 9 on iphone11_ios17), 6 by metadata_v2 and the "
        "transport hash (on hc_ios27, whose client_attachment_store_keys is empty) and 1 by the "
        "transport hash alone (on hc_ios18_7). The store that holds "
        "each link is the lightspeed copy <account id>.db in the container shown by the Source File "
        "path, and it is listed with the media bank files in the artifact's source paths. On every "
        "linked row Account ID equals the account id in that store's file name. "
        "Message Timestamp is display_ts_ms of the attachment's client_messages row, read as in "
        "Facebook Messenger - Client Messages, and it is filled on all 21 linked rows. Thread "
        "Participant IDs is resolved as in that artifact. Sender ID is the sender's client contact "
        "key mapped through fb_transport_contacts the same way, but it is not looked up in contacts, "
        "so it is filled where that artifact would leave Sender ID blank; no such row occurs on these "
        "corpora. Attachment MIME Type and "
        "Attachment Size are client_attachments.mime_type and filesize as stored; on iphone11_ios17 "
        "two linked attachments record neither. "
        "Name Hash Matches Content reads Yes when the hash in the file name equals the URL-safe "
        "base64 SHA-256 of the file's bytes, computed by this artifact, No when it does not, and is "
        "blank when the name carries no hash. Of the 18 files named att. or prev., the hash and an "
        "extension, 15 read Yes. The other 3 are prev. files: on hickman_ios15 one whose name "
        "repeats the hash of the att. file of the same attachment, and on hc_ios18_7 and hc_ios27 "
        "one file that is byte for byte the same on both, and each corpus links it to a JPEG attachment "
        "recorded at 81,870 bytes while the file holds 68,382. Why those names differ from the "
        "bytes is not established. "
        "On hc_ios27 three files are named with an attachment pk and # before att., two of them "
        "starting disk-block-file- and ending in -131072-1 or -131072-2; that suffix is reported as "
        "stored in File Name and its meaning is not established. Each holds 131,072 bytes, all "
        "three link by metadata_v2 and the transport hash to one video attachment recorded at 40,640,840 bytes, the number "
        "before # equals that attachment's pk on all three, and all three read No, so none is the "
        "whole recorded file. Whether each holds bytes of that video was not checked, because the "
        "whole video is not on the image. Facebook Messenger - Client Messages never "
        "shows such a file as a message's media. "
        "2 files are linked to no attachment, a WebP file of 155,058 bytes with a "
        "32-character hexadecimal name, byte for byte the same on hc_ios18_7 and on hc_ios27; on hc_ios27 neither the name "
        "nor its MD5, SHA-1 or SHA-256 matches any of 104,319 non-empty text and blob values read from the 10 "
        "SQLite files the app keeps in lightspeed-userDatabases, lightspeed-TAMStorage and the cask "
        "store, and the name is not the MD5 of the file's bytes. Four virtual tables in each of the "
        "two mailbox copies could not be read and were not searched. "
        "Each of the four corpora with a media bank holds one account, so Account ID holds one "
        "value on every row of each. On hickman_ios15 and iphone11_ios17 every row's Linked By holds "
        "the same value, 'store key persisted_path; advanced_crypto_transport_attachments "
        "plaintext_hash'. Also, on iphone11_ios17 Name Hash Matches Content reads Yes on "
        "every row; on hickman_ios15 Attachment MIME Type holds image/jpeg and Thread Participant "
        "IDs one value on every row. On hc_ios18_7 Message Timestamp is filled on 2 of 3 rows, "
        "because the other file is linked to no attachment. "
        "dexter_ios18, hc_ios26, otto_ios17 and wilkerson_iphone16_ios26 carry Messenger's mailbox "
        "with no file under media_bank.",
        "paths": (
            "*/lightspeed-TAMStorage/media_bank/*",
            "*/lightspeed-userDatabases/*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 0 rows",
            "hc_ios17_2": "iOS 17.2.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 3 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 0 rows",
            "hc_ios27": "iOS 27.2 | Messenger 586.0.0 | 7 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 4 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 9 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 0 rows",
            "wilkerson_iphone16_ios26": "iOS 26.5.2 | Messenger 582.0.0 | 0 rows",
        },
    },
    "facebookMessengerSecretConversations": {
        "name": "Facebook Messenger - Secret Conversations",
        "description": "Rows from the secure_messages table of the Facebook Messenger msys mailbox. The "
        "text and attachment values are reported as stored. The table held no rows on any tested "
        "store, so whether those values are encrypted was not observed; the attachment column is "
        "named secure_message_attachments_encrypted.",
        "author": "@stark4n6",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-09-17",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from both containers that hold Messenger's msys mailbox: lightspeed-userDatabases in the "
        "shared app group group.com.facebook.Messenger, and cask/<account "
        "id>/FBMessagingMailboxCaskStore/<n>/fb-msys-<account id>.db in the shared app group "
        "group.com.facebook.Facebook. Both group identifiers were read from those groups' own container "
        "metadata on the tested images. Records identical in every reported value are merged into one row "
        "whose Source File cell lists each file they were found in; records differing in any value are "
        "reported separately, so one held in both copies can still appear twice when a value differs "
        "between them. The secure_messages table holds no rows on any of the msys stores measured, "
        "so this artifact reports nothing on the corpora run and which "
        "value differs between the copies is not established for it. Of the 25 registered corpora run, 4 "
        "carry the Facebook app's copy and no lightspeed copy, and 2 of those 4 (hexordia_ios1651, "
        "iphone12_ios18) have no Messenger app bundle on the image at all.",
        "paths": (
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 0 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 0 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 0 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 0 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 0 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 0 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 0 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 0 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 0 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
        },
    },
    "facebookMessengerConversationGroups": {
        "name": "Facebook Messenger - Conversation Groups",
        "description": "Conversation threads from the thread_participant_detail view of the Facebook "
        "Messenger msys mailbox, with the thread key, the participants and the last activity "
        "time.",
        "author": "@stark4n6",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-09-17",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from both containers that hold Messenger's msys mailbox: lightspeed-userDatabases in the "
        "shared app group group.com.facebook.Messenger, and cask/<account "
        "id>/FBMessagingMailboxCaskStore/<n>/fb-msys-<account id>.db in the shared app group "
        "group.com.facebook.Facebook. Both group identifiers were read from those groups' own container "
        "metadata on the tested images. Records identical in every reported value are merged into one row "
        "whose Source File cell lists each file they were found in; records differing in any value are "
        "reported separately, so one held in both copies can still appear twice when a value differs "
        "between them. Of the 9 corpora that report rows, 4 carry both copies: on abe_ios16 all 6 rows "
        "were merged, and on hc_ios18_7 and otto_ios17 the pair reported separately holds a different "
        "Timestamp (Last Activity) in each copy. Of the 25 registered corpora run, 4 carry the Facebook "
        "app's copy and no lightspeed copy, and 2 of those 4 (hexordia_ios1651, iphone12_ios18) have no "
        "Messenger app bundle on the image at all.",
        "paths": (
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "brand-facebook",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 6 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 2 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 2 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 2 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 1 row",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 1 row",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 4 rows",
            "iphone12_ios18": "iOS 18.7 | 0 rows",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 3 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
        },
    },
    "facebookMessengerContacts": {
        "name": "Facebook Messenger - Contacts",
        "description": "Contacts from the contacts table of the Facebook Messenger msys mailbox, with the "
        "Facebook id, names and profile picture link as stored."
        " A row is a user record the app holds; it does not show that the account added or "
        "messaged that user.",
        "author": "@stark4n6",
        "creation_date": "2021-03-03",
        "last_update_date": "2026-09-17",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Username is the name column. Is App User reads Yes where is_messenger_user is 1 "
        "and is blank where it is 0. Read from both containers that hold Messenger's msys mailbox: "
        "lightspeed-userDatabases in the shared app group group.com.facebook.Messenger, and "
        "cask/<account id>/FBMessagingMailboxCaskStore/<n>/fb-msys-<account id>.db in the shared "
        "app group group.com.facebook.Facebook. Both group identifiers were read from those "
        "groups' own container metadata on the tested images. Records identical in every reported "
        "value are merged into one row whose Source File cell lists each file they were found in; "
        "records differing in any value are reported separately, so one held in both copies can "
        "still appear twice when a value differs between them. Of the 10 corpora that report rows, "
        "those carrying both copies had contacts appear in both with a different Profile Pic URL, "
        "differing in the oh and _nc_ohc query parameters the address carries, so those rows did "
        "not merge. Of the 25 registered corpora run, 4 carry the Facebook app's copy and no "
        "lightspeed copy, and 2 of those 4 (hexordia_ios1651, iphone12_ios18) have no Messenger app "
        "bundle on the image at all.",
        "paths": (
            "*/lightspeed-userDatabases/*.db*",
            "*/FBMessagingMailboxCaskStore/*/fb-msys-*.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "abe_ios16": "iOS 16.5 | Messenger 414.0 | 14 rows",
            "adams_iphone12mini": "iOS 17.1.1 | 0 rows",
            "ai16_ios26_sysdiag": "iOS 26.5.2 | 0 rows",
            "cookbook_ios1751": "iOS 17.5.1 | 0 rows",
            "ctf2020_ios12": "iOS 12.4 | 0 rows",
            "dexter_ios18": "iOS 18.3.2 | Messenger 526.0.0 | 8 rows",
            "falken_ios26": "iOS 26.2.1 | 0 rows",
            "felix23_ios16": "iOS 16.5 | 0 rows",
            "felix_ios17": "iOS 17.6.1 | 0 rows",
            "fsfull002_ios17": "iOS 17.1 | Messenger 408.1 | 5 rows",
            "hc_ios18_7": "iOS 18.7.8 | Messenger 557.0.0 | 5 rows",
            "hc_ios26": "iOS 26.5.2 | Messenger 570.0.0 | 2 rows",
            "hc_ios26_sysdiag": "iOS 26.6 | 0 rows",
            "hexordia_ios1651": "iOS 16.5.1 | 2 rows",
            "hickman_ios13": "iOS 13.3.1 | 0 rows",
            "hickman_ios14": "iOS 14.3 | 0 rows",
            "hickman_ios15": "iOS 15.3.1 | Messenger 405.0 | 2 rows",
            "iphone11_ios17": "iOS 17.3 | Messenger 468.1.0 | 3 rows",
            "iphone12_ios18": "iOS 18.7 | 1 row",
            "iphone14plus_ios18": "iOS 18.0 | 0 rows",
            "iphone14plus_ios18_mvs2025": "iOS 18.0 | 0 rows",
            "jess_ios15": "iOS 15.0.2 | 0 rows",
            "magnet_ios16": "iOS 16.1.1 | 0 rows",
            "otto_ios17": "iOS 17.5.1 | Messenger 471.0.0 | 13 rows",
            "rodeo_ios17_sysdiag": "iOS 17.3 | 0 rows",
        },
    },
}


import base64
import hashlib
import json
import re
from pathlib import Path

from scripts.ilapfuncs import (
    artifact_processor,
    check_in_media,
    convert_unix_ts_to_utc,
    does_column_exist_in_db,
    does_table_exist_in_db,
    does_view_exist_in_db,
    get_sqlite_db_records,
)

CLIENT_MESSAGES = "client_messages"
FB_TRANSPORT_CONTACTS = "fb_transport_contacts"
CLIENT_PARTICIPANTS = "client_participants"
CLIENT_ATTACHMENT_STORE_KEYS = "client_attachment_store_keys"
CLIENT_ATTACHMENTS = "client_attachments"
ADVANCED_CRYPTO_TRANSPORT_ATTACHMENTS = "advanced_crypto_transport_attachments"
CONTACTS = "contacts"
THREAD_MESSAGES = "thread_messages"
THREAD_PARTICIPANT_DETAIL = "thread_participant_detail"
SECURE_MESSAGES = "secure_messages"


def _database_files_with_view(context, view):
    db_list = []
    for file_found in context.get_files_found():
        if str(file_found).endswith(".db") and does_view_exist_in_db(file_found, view):
            db_list.append(file_found)
        else:
            continue
    return db_list


def _database_files_with_table(context, table):
    db_list = []
    for file_found in context.get_files_found():
        if str(file_found).endswith(".db") and does_table_exist_in_db(
            file_found, table
        ):
            db_list.append(file_found)
        else:
            continue
    return db_list


def _media_files(context):
    # The media bank glob also matches its folders, so only files are kept.
    return [
        str(file_found)
        for file_found in context.get_files_found()
        if "/lightspeed-TAMStorage/" in str(file_found).replace("\\", "/")
        and Path(file_found).is_file()
    ]



def _merge_duplicate_records(data_list):
    """Collapse records read twice because the device carries two mailbox copies.

    Messenger keeps the same msys mailbox under lightspeed-userDatabases and under
    FBMessagingMailboxCaskStore. A record present in both is one record, so it is
    reported once with every file it was found in listed in its Source File cell.
    Records that differ in any reported value are left alone.
    """
    sources_by_record = {}
    order = []
    for record in data_list:
        values, source = record[:-1], record[-1]
        if values not in sources_by_record:
            sources_by_record[values] = []
            order.append(values)
        if source not in sources_by_record[values]:
            sources_by_record[values].append(source)
    return [values + ("; ".join(sources_by_record[values]),) for values in order]

_CLIENT_MESSAGES_QUERY = """
    SELECT
        client_messages.display_ts_ms,
        {local_send_ts},
        client_messages.thread_pk,
        CASE
            WHEN {sender_id} = _user_info.facebook_user_id
                THEN contacts.name || ' (Local User)'
            ELSE contacts.name
        END,
        contacts.id,
        CASE
            WHEN {sender_id} = _user_info.facebook_user_id THEN 'Sent'
            ELSE 'Received'
        END AS "Message Direction",
        client_messages.text,
        CASE client_messages.message_content_type
            WHEN 2 THEN 'Yes'
            ELSE ''
        END AS "Attachment-Image",
        client_attachments.filename,
        client_attachments.mime_type,
        client_attachments.filesize,
        client_attachments.pk,
        client_attachments.content_token,
        client_attachments.preview_content_token,
        {metadata_v2}
    FROM client_messages
    {transport_join}
    LEFT JOIN contacts
        ON contacts.id = {sender_id}
    LEFT JOIN client_attachments
        ON client_messages.pk = client_attachments.message_pk
    LEFT JOIN _user_info
    ORDER BY client_messages.display_ts_ms ASC, client_messages.rowid{transport_order},
        contacts.rowid, client_attachments.rowid, _user_info.rowid
    """

# client_attachment_store_keys.attachment_pk is a foreign key to client_attachments (pk). An
# attachment can hold a key for its full-size content and one for its preview, so the key whose
# content_token is the attachment's own is preferred, then the preview's, then the first key.
_STORE_KEYS_QUERY = """
    SELECT attachment_pk, content_token, persisted_path
    FROM client_attachment_store_keys
    WHERE persisted_path IS NOT NULL AND persisted_path <> ''
    ORDER BY rowid
    """

# client_participants.contact_pk is a client contact key, mapped to a Facebook user id the
# same way the sender is.
_PARTICIPANTS_QUERY = """
    SELECT client_participants.thread_pk,
        {participant_id}
    FROM client_participants
    {transport_join}
    """

_TRANSPORT_JOIN = """LEFT JOIN fb_transport_contacts
        ON fb_transport_contacts.client_contact_pk = client_messages.sender_contact_pk"""

# client_messages declares sender_contact_pk a foreign key to client_contacts (pk), so it is a
# client contact key, while contacts.id and _user_info.facebook_user_id hold Facebook user ids.
# fb_transport_contacts maps between the two, and it is the store's own resolution path: the
# app's armadillo_participants view reaches a client participant's contact row through
# fb_unified_contacts, which joins fb_transport_contacts on its server_contact_id directly on
# the newer stores and through an intermediate fb_client_contacts view on the older ones.
# Falling back to the raw key covers a store that does not carry the mapping table.
_SENDER_ID_VIA_TRANSPORT = (
    "COALESCE(fb_transport_contacts.server_contact_id, client_messages.sender_contact_pk)"
)
_SENDER_ID_DIRECT = "client_messages.sender_contact_pk"


def _client_messages_query(has_transport_contacts, has_local_send_ts, has_metadata_v2=False):
    # local_send_ts_ms is absent from the older stores (hickman_ios15, Messenger 405.0), and
    # client_attachments.metadata_v2 from hickman_ios15 and iphone11_ios17.
    local_send_ts = "client_messages.local_send_ts_ms" if has_local_send_ts else "NULL"
    metadata_v2 = "client_attachments.metadata_v2" if has_metadata_v2 else "NULL"
    if has_transport_contacts:
        return _CLIENT_MESSAGES_QUERY.format(
            sender_id=_SENDER_ID_VIA_TRANSPORT, transport_join=_TRANSPORT_JOIN,
            transport_order=', fb_transport_contacts.rowid', local_send_ts=local_send_ts,
            metadata_v2=metadata_v2,
        )
    return _CLIENT_MESSAGES_QUERY.format(
        sender_id=_SENDER_ID_DIRECT, transport_join="", transport_order="",
        local_send_ts=local_send_ts, metadata_v2=metadata_v2,
    )


def _participants_query(has_transport_contacts):
    if has_transport_contacts:
        return _PARTICIPANTS_QUERY.format(
            participant_id="COALESCE(fb_transport_contacts.server_contact_id, "
            "client_participants.contact_pk)",
            transport_join="""LEFT JOIN fb_transport_contacts
        ON fb_transport_contacts.client_contact_pk = client_participants.contact_pk""",
        )
    return _PARTICIPANTS_QUERY.format(
        participant_id="client_participants.contact_pk", transport_join=""
    )


def _thread_participants(file_found, has_transport_contacts):
    """{client thread pk: sorted participant Facebook user ids, comma joined}.

    client_threads.pk is assigned locally by each mailbox copy, so the same conversation
    carries a different pk in each. The participants' Facebook user ids are the same in
    both, so they are what identifies the conversation across copies.
    """
    if not does_table_exist_in_db(file_found, CLIENT_PARTICIPANTS):
        return {}
    participants = {}
    for thread_pk, participant_id in get_sqlite_db_records(
        file_found, _participants_query(has_transport_contacts)
    ):
        if participant_id is not None:
            participants.setdefault(thread_pk, set()).add(str(participant_id))
    return {
        thread_pk: ", ".join(sorted(ids)) for thread_pk, ids in participants.items()
    }


def _store_keys(file_found):
    """{attachment pk: [(content token, persisted path), ...]} in table order."""
    if not does_table_exist_in_db(file_found, CLIENT_ATTACHMENT_STORE_KEYS):
        return {}
    keys = {}
    for attachment_pk, token, persisted_path in get_sqlite_db_records(
        file_found, _STORE_KEYS_QUERY
    ):
        keys.setdefault(attachment_pk, []).append((token, persisted_path))
    return keys


def _persisted_paths(candidates, content_token, preview_token):
    """The attachment's recorded paths in preference order, without repeats."""
    ordered = []
    for wanted in (content_token, preview_token):
        if wanted:
            ordered.extend(path for token, path in candidates if token == wanted)
    ordered.extend(path for _token, path in candidates)
    return list(dict.fromkeys(ordered))


def _persisted_path(candidates, content_token, preview_token):
    paths = _persisted_paths(candidates, content_token, preview_token)
    return paths[0] if paths else ""


def _media_for(paths, container, media_index):
    """(path, staged file) for the first recorded path whose file is present in the
    container, else (the preferred path, None)."""
    if container is not None:
        for path in paths:
            media_file = media_index.get((container, path))
            if media_file:
                return path, media_file
    return (paths[0] if paths else ""), None


_NO_PARTICIPANTS = "no participants recorded, client thread pk "


def _ms_to_utc(value):
    return convert_unix_ts_to_utc(value) if value != "" else ""


_LIGHTSPEED_DATABASES = "/lightspeed-userDatabases/"
_TAM_STORAGE = "/lightspeed-TAMStorage/"


def _media_bank_index(media_files):
    """{(folder holding lightspeed-TAMStorage, path under it): staged file}.

    client_attachment_store_keys.persisted_path is relative to the lightspeed-TAMStorage
    folder (it starts media_bank/), which sits beside lightspeed-userDatabases in the same
    container. A file is found by that container and the recorded path, never by its file
    name alone, so a file of the same name in another container is never linked.
    """
    index = {}
    for media_file in media_files:
        normalized = media_file.replace("\\", "/")
        if _TAM_STORAGE not in normalized:
            continue
        container, persisted_path = normalized.rsplit(_TAM_STORAGE, 1)
        index.setdefault((container, persisted_path), media_file)
    return index


def _media_container(file_found):
    """The folder holding lightspeed-userDatabases for a lightspeed store, else None."""
    normalized = str(file_found).replace("\\", "/")
    if _LIGHTSPEED_DATABASES not in normalized:
        return None
    return normalized.rsplit(_LIGHTSPEED_DATABASES, 1)[0]


# A media bank file named att.<hash>.<ext> or prev.<hash>.<ext>, where <hash> is a SHA-256
# in URL-safe base64 without padding (43 characters). The other names seen are a piece of a
# file being fetched, <attachment pk>#att.<hash>.<ext> and
# disk-block-file-<attachment pk>#att.<hash>.<ext>-<n>-<n>, and a 32-character hexadecimal
# name. Only the first form is ever linked to a message as its media.
_HASH_NAMED_FILE = re.compile(r"^(att|prev)\.([A-Za-z0-9_-]{43})\.[A-Za-z0-9]+$")
_PIECE_NAMED_FILE = re.compile(
    r"^(?:disk-block-file-)?\d+#(?:att|prev)\.([A-Za-z0-9_-]{43})\.[A-Za-z0-9]+(?:-\d+-\d+)?$"
)


def _name_hash(file_name):
    """The hash a media bank file name carries, whole file or piece, else None."""
    match = _HASH_NAMED_FILE.match(file_name)
    if match:
        return match.group(2)
    match = _PIECE_NAMED_FILE.match(file_name)
    return match.group(1) if match else None


def _url_safe(hash_value):
    """A standard base64 hash as the media bank writes it in a file name."""
    if not isinstance(hash_value, str) or not hash_value:
        return None
    return hash_value.replace("+", "-").replace("/", "_").rstrip("=")


def _metadata_hashes(metadata_v2):
    """The plaintext_hash values of a client_attachments.metadata_v2 value, in URL-safe
    form. A value that is not JSON, or not shaped as seen, gives none."""
    if not isinstance(metadata_v2, str) or not metadata_v2:
        return []
    try:
        parsed = json.loads(metadata_v2)
    except ValueError:
        return []
    if not isinstance(parsed, dict):
        return []
    hashes = []
    for _slot, entry in sorted(parsed.items()):
        if isinstance(entry, dict):
            value = _url_safe(entry.get("plaintext_hash"))
            if value and value not in hashes:
                hashes.append(value)
    return hashes


_TRANSPORT_HASHES_QUERY = """
    SELECT client_attachment_pk, plaintext_hash
    FROM advanced_crypto_transport_attachments
    ORDER BY pk
    """

_METADATA_HASH_BASIS = "metadata_v2 plaintext_hash"
_TRANSPORT_HASH_BASIS = "advanced_crypto_transport_attachments plaintext_hash"


def _transport_hashes(file_found):
    """{attachment pk: [hash, ...]} from advanced_crypto_transport_attachments, whose
    client_attachment_pk the schema declares a foreign key to client_attachments. Each
    plaintext_hash is a 32-byte BLOB, written here in URL-safe base64 without padding,
    the form a media bank file name carries. A value of another type or size gives none."""
    if not does_table_exist_in_db(file_found, ADVANCED_CRYPTO_TRANSPORT_ATTACHMENTS):
        return {}
    hashes = {}
    for attachment_pk, value in get_sqlite_db_records(file_found, _TRANSPORT_HASHES_QUERY):
        if isinstance(value, bytes) and len(value) == 32:
            encoded = base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")
            if encoded not in hashes.setdefault(attachment_pk, []):
                hashes[attachment_pk].append(encoded)
    return hashes


def _media_bank_account(persisted_path):
    """The account folder of a media bank path, media_bank/<transport>/<account>/..."""
    parts = persisted_path.split("/")
    if len(parts) >= 4 and parts[0] == "media_bank":
        return parts[2]
    return None


def _hash_named_index(media_index):
    """{(container, account, hash): [(path, staged file), ...]} for att. and prev. files,
    att. first, so a lookup by a recorded hash stays inside one container and account."""
    index = {}
    for (container, persisted_path), media_file in media_index.items():
        match = _HASH_NAMED_FILE.match(persisted_path.rsplit("/", 1)[-1])
        account = _media_bank_account(persisted_path)
        if not match or account is None:
            continue
        index.setdefault((container, account, match.group(2)), []).append(
            (match.group(1) != "att", persisted_path, media_file)
        )
    return {
        key: [(path, media_file) for _order, path, media_file in sorted(files)]
        for key, files in index.items()
    }


def _media_by_hash(hashes, container, account, hash_index):
    """(path, staged file) for the first att., else prev., file named by a recorded hash."""
    if container is None:
        return "", None
    found = []
    for hash_value in hashes:
        found.extend(hash_index.get((container, account, hash_value), []))
    found.sort(key=lambda item: not item[0].rsplit("/", 1)[-1].startswith("att."))
    return found[0] if found else ("", None)


_ACCOUNT_DB_NAME = re.compile(r"^(?:fb-msys-)?(\d+)\.db$")


def _account_of(file_found):
    """The account id in a mailbox file name, <id>.db or fb-msys-<id>.db, else the path."""
    name = Path(str(file_found)).name
    match = _ACCOUNT_DB_NAME.match(name)
    return match.group(1) if match else str(file_found)


def _same_time(left, right):
    """Two millisecond times are one record's time when equal, or when one is a whole
    second and the other falls within that second, because one copy can hold a time
    only to the second (hc_ios18_7, see the notes)."""
    if left == right:
        return True
    if not isinstance(left, int) or not isinstance(right, int):
        return False
    if left // 1000 != right // 1000:
        return False
    return left % 1000 == 0 or right % 1000 == 0


def _merge_across_copies(data_list, accounts, volatile=(), keep_apart=None, times=()):
    """Report a record held in both mailbox copies once.

    A row merges only into a row read from a different file of the same account, and each
    kept row takes at most one row from each other file, so two identical rows read from
    one file are both kept. volatile holds groups of column indexes left out of the
    comparison, except that two different non-blank values still keep rows apart. A group
    is filled as a whole from the merged row when that row has more of the group's values,
    so values that belong together (a media file and its path) always come from one copy.
    Source File, last, lists every file. A row for which keep_apart returns true never
    merges with a row from another file. times holds indexes of millisecond times
    compared by _same_time; the merged row keeps the value that is not a whole second.
    """
    groups = [tuple(group) for group in volatile]
    skip = {index for group in groups for index in group}
    time_indexes = tuple(times)

    def key_value(index, value):
        if index in time_indexes and isinstance(value, int):
            return value // 1000
        return value

    def filled(row, group):
        return sum(row[index] not in ("", None) for index in group)

    def compatible(row, other):
        # A value held in one copy and blank in the other does not split a record; two
        # different values do.
        return all(
            row[index] in ("", None) or other[index] in ("", None) or row[index] == other[index]
            for index in skip
        ) and all(_same_time(row[index], other[index]) for index in time_indexes)

    kept = []
    by_key = {}
    for row in data_list:
        source = row[-1]
        key = (accounts.get(source, source),
               tuple(key_value(i, v) for i, v in enumerate(row[:-1]) if i not in skip))
        if keep_apart is not None and keep_apart(row):
            key = (source,) + key
        target = None
        for candidate in by_key.get(key, []):
            if source not in candidate["sources"] and compatible(row, candidate["row"]):
                target = candidate
                break
        if target is None:
            entry = {"row": list(row), "sources": [source]}
            kept.append(entry)
            by_key.setdefault(key, []).append(entry)
            continue
        target["sources"].append(source)
        for index in time_indexes:
            if isinstance(row[index], int) and row[index] % 1000:
                target["row"][index] = row[index]
        for group in groups:
            if filled(row, group) > filled(target["row"], group):
                for index in group:
                    target["row"][index] = row[index]
    for entry in kept:
        entry["row"][-1] = "; ".join(entry["sources"])
    return [tuple(entry["row"]) for entry in kept]


def _source_path(context, files_found):
    if not files_found:
        return ""
    return "\n".join(
        context.get_relative_path(file_found) for file_found in files_found
    )


@artifact_processor
def facebookMessengerCalls(context):
    data_list = []

    database_files_found = _database_files_with_view(context, THREAD_MESSAGES)
    source_path = _source_path(context, database_files_found)

    data_headers = (
        ("Timestamp", "datetime"),
        "Sender Name",
        "Sender ID",
        "Call Type",
        "Call Duration/Subtitle",
        "Source File",
    )

    query = """
    SELECT
        thread_messages.timestamp_ms,
        contacts.name,
        thread_messages.sender_id,
        attachments.title_text,
        attachments.subtitle_text
    FROM thread_messages
    LEFT JOIN contacts
        ON thread_messages.sender_id = contacts.id
    LEFT JOIN attachments
        ON thread_messages.message_id = attachments.message_id
    WHERE attachments.title_text like '%call%'
    """

    if database_files_found:
        for file_found in database_files_found:
            db_records = get_sqlite_db_records(file_found, query)
            for record in db_records:
                timestamp = ""
                sender_name = ""
                sender_id = ""
                call_type = ""
                call_duration = ""

                if record[0] > 0:
                    timestamp = convert_unix_ts_to_utc(record[0])
                else:
                    timestamp = record[0]

                sender_name = record[1]
                sender_id = record[2]
                call_type = record[3]
                call_duration = record[4]
                # NOTE: this pattern is repeated on this file and it can be
                #   replaced by unpacking the record over the variables
                #   we don't even need to initialize the varibles beforehand

                data_list.append(
                    (
                        timestamp,
                        sender_name,
                        sender_id,
                        call_type,
                        call_duration,
                        context.get_relative_path(file_found),
                    )
                )

        return data_headers, _merge_duplicate_records(data_list), source_path
    else:
        return data_headers, _merge_duplicate_records(data_list), source_path


@artifact_processor
def facebookMessengerChats(context):
    data_list = []

    database_files_found = _database_files_with_view(context, THREAD_MESSAGES)
    source_path = _source_path(context, database_files_found)

    data_headers = (
        ("Timestamp", "datetime"),
        "Message Direction",
        "Sender Name",
        "Message",
        "Sender ID",
        "Attachment",
        "Attachment Name",
        "Attachment Size",
        "Title Text",
        "Subtitle Text",
        "Thread ID",
        "Source File",
    )

    query = """
    SELECT
	thread_messages.timestamp_ms,
	CASE 
        WHEN (SELECT CASE
		WHEN _user_info.facebook_user_id IS NOT NULL THEN 'Sent'
		ELSE 'Received'
	END) = 'Sent' THEN COALESCE(contacts.name, '') || ' (Local User)'
        ELSE contacts.name
    END,
	contacts.id,
	CASE
		WHEN _user_info.facebook_user_id IS NOT NULL THEN 'Sent'
		ELSE 'Received'
	END AS "Message Direction",
	thread_messages.text,
	CASE thread_messages.has_attachment
		WHEN NULL THEN ''
		WHEN 1 THEN 'Yes'
	END AS Attachment,
	attachments.filename,
	attachments.filesize,
	attachment_items.title_text,
    attachment_items.subtitle_text,
    thread_messages.thread_key
    FROM thread_messages
    LEFT JOIN contacts
        ON thread_messages.sender_id = contacts.id
    LEFT JOIN attachments
        ON thread_messages.message_id = attachments.message_id
    LEFT JOIN attachment_items
        ON thread_messages.message_id = attachment_items.message_id
    LEFT JOIN _user_info
        ON thread_messages.sender_id = _user_info.facebook_user_id
    WHERE attachment_items.title_text IS NULL or attachment_items.title_text NOT LIKE '%call%'
    ORDER BY thread_messages.timestamp_ms ASC
    """

    if database_files_found:
        for file_found in database_files_found:
            db_records = get_sqlite_db_records(file_found, query)
            for record in db_records:
                timestamp = ""
                sender_name = ""
                sender_id = ""
                message_direction = ""
                message = ""
                attachment = ""
                attachment_name = ""
                attachment_size = ""
                title_text = ""
                subtitle_text = ""
                thread_id = ""

                if record[0] > 0:
                    timestamp = convert_unix_ts_to_utc(record[0])
                else:
                    timestamp = record[0]

                sender_name = record[1]
                sender_id = record[2]
                message_direction = record[3]
                message = record[4]
                attachment = record[5]
                attachment_name = record[6]
                attachment_size = record[7]
                title_text = record[8]
                subtitle_text = record[9]
                thread_id = record[10]

                data_list.append(
                    (
                        timestamp,
                        message_direction,
                        sender_name,
                        message,
                        sender_id,
                        attachment,
                        attachment_name,
                        attachment_size,
                        title_text,
                        subtitle_text,
                        thread_id,
                        context.get_relative_path(file_found),
                    )
                )

        return data_headers, _merge_duplicate_records(data_list), source_path
    else:
        return data_headers, _merge_duplicate_records(data_list), source_path


@artifact_processor
def facebook_messenger_client_chats(context):
    data_list = []

    database_files_found = _database_files_with_table(context, CLIENT_MESSAGES)
    source_path = _source_path(context, database_files_found)

    media_index = _media_bank_index(_media_files(context))
    hash_index = _hash_named_index(media_index)
    accounts = {}

    data_headers = (
        ("Timestamp", "datetime"),
        ("Local Send Timestamp", "datetime"),
        "Message Direction",
        "Sender Name",
        "Message",
        ("Image", "media"),
        "Thread Participant IDs",
        "Sender ID",
        "Attachment-Image",
        "Attachment Name",
        "Attachment MIME Type",
        "Attachment Size",
        "Attachment Persisted Path",
        "Source File",
    )

    for file_found in database_files_found:
        has_transport_contacts = does_table_exist_in_db(file_found, FB_TRANSPORT_CONTACTS)
        has_local_send_ts = does_column_exist_in_db(
            file_found, CLIENT_MESSAGES, "local_send_ts_ms"
        )
        has_metadata_v2 = does_column_exist_in_db(
            file_found, CLIENT_ATTACHMENTS, "metadata_v2"
        )
        participants = _thread_participants(file_found, has_transport_contacts)
        store_keys = _store_keys(file_found)
        transport_hashes = _transport_hashes(file_found)
        container = _media_container(file_found)
        relative_source = context.get_relative_path(file_found)
        accounts[relative_source] = _account_of(file_found)

        db_records = get_sqlite_db_records(
            file_found,
            _client_messages_query(has_transport_contacts, has_local_send_ts, has_metadata_v2),
        )
        for record in db_records:
            # display_ts_ms is declared NOT NULL, so a row the app holds no time for
            # carries a sentinel instead of a null. Both sentinels seen are negative, so
            # the test below already separates them from real times; reporting the value
            # itself in a datetime column would assert an instant the store does not
            # record, so no time is reported for those rows. See this artifact's notes.
            # Times stay in milliseconds until the copies are merged, so two messages in
            # the same second never compare equal.
            timestamp = record[0] if record[0] > 0 else ""
            local_send_ts = record[1] if isinstance(record[1], int) and record[1] > 0 else ""

            attachment_pk = record[11]
            candidates = store_keys.get(attachment_pk, []) if attachment_pk is not None else []
            attachment_persisted_path, media_file = _media_for(
                _persisted_paths(candidates, record[12], record[13]), container, media_index
            )
            if media_file is None and not candidates:
                # No store key: the media bank names a whole file after a plaintext_hash
                # the store records, in metadata_v2 (hc_ios27) or in
                # advanced_crypto_transport_attachments (hc_ios18_7). Attachment Persisted
                # Path stays the store key's, so it is left blank. See the notes.
                hashes = list(dict.fromkeys(
                    _metadata_hashes(record[14]) + transport_hashes.get(attachment_pk, [])
                ))
                _path, media_file = _media_by_hash(
                    hashes, container, accounts[relative_source], hash_index,
                )
            media_file_found = ""
            if media_file:
                media_file_found = check_in_media(media_file, Path(media_file).name)

            thread = participants.get(record[2])
            if not thread:
                thread = f"{_NO_PARTICIPANTS}{record[2]}"

            data_list.append(
                (
                    timestamp,
                    local_send_ts,
                    record[5],
                    record[3],
                    record[6],
                    media_file_found or "",
                    thread,
                    record[4],
                    record[7],
                    record[8],
                    record[9] or "",
                    record[10],
                    attachment_persisted_path,
                    relative_source,
                )
            )

    # Local Send Timestamp (1), Attachment MIME Type (10), and the image and its persisted
    # path (5, 12) can be recorded in one copy and blank in the other, so a blank does not
    # split a record; the image and its path are taken together from one copy.
    # A thread with no participant rows has only its local pk, which means nothing in the
    # other copy, so its rows are never merged across files.
    merged = _merge_across_copies(
        data_list, accounts, volatile=((1,), (5, 12), (10,)),
        keep_apart=lambda row: row[6].startswith(_NO_PARTICIPANTS), times=(0,),
    )
    merged = [
        (_ms_to_utc(row[0]), _ms_to_utc(row[1])) + row[2:] for row in merged
    ]
    return data_headers, merged, source_path


# One row per client_attachments record, with the message it belongs to. The sender is
# resolved the same way as in client_messages.
_ATTACHMENT_MESSAGES_QUERY = """
    SELECT client_attachments.pk,
        client_attachments.mime_type,
        client_attachments.filesize,
        client_messages.display_ts_ms,
        client_messages.thread_pk,
        {sender_id},
        {metadata_v2}
    FROM client_attachments
    LEFT JOIN client_messages
        ON client_messages.pk = client_attachments.message_pk
    {transport_join}
    ORDER BY client_attachments.rowid{transport_order}
    """


def _attachment_messages_query(has_transport_contacts, has_metadata_v2):
    metadata_v2 = "client_attachments.metadata_v2" if has_metadata_v2 else "NULL"
    if has_transport_contacts:
        return _ATTACHMENT_MESSAGES_QUERY.format(
            sender_id=_SENDER_ID_VIA_TRANSPORT, transport_join=_TRANSPORT_JOIN,
            transport_order=", fb_transport_contacts.rowid", metadata_v2=metadata_v2,
        )
    return _ATTACHMENT_MESSAGES_QUERY.format(
        sender_id=_SENDER_ID_DIRECT, transport_join="", transport_order="",
        metadata_v2=metadata_v2,
    )


def _sha256_and_size(file_path):
    """(URL-safe base64 SHA-256 without padding, size in bytes) of a file's bytes."""
    digest = hashlib.sha256()
    size = 0
    with open(file_path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
            size += len(chunk)
    return base64.urlsafe_b64encode(digest.digest()).decode("ascii").rstrip("="), size


def _attachment_links(file_found, has_transport_contacts):
    """Per attachment pk: (mime type, size, message time, thread pk, sender id,
    [(hash, basis), ...]).

    The first row read for an attachment is kept, so a second fb_transport_contacts row
    for one sender cannot repeat it (the stores carry a UNIQUE index on
    client_contact_pk, see the client messages notes)."""
    has_metadata_v2 = does_column_exist_in_db(file_found, CLIENT_ATTACHMENTS, "metadata_v2")
    transport_hashes = _transport_hashes(file_found)
    attachments = {}
    for record in get_sqlite_db_records(
        file_found, _attachment_messages_query(has_transport_contacts, has_metadata_v2)
    ):
        if record[0] in attachments:
            continue
        hashes = [(value, _METADATA_HASH_BASIS) for value in _metadata_hashes(record[6])]
        hashes += [(value, _TRANSPORT_HASH_BASIS)
                   for value in transport_hashes.get(record[0], [])]
        attachments[record[0]] = record[1:6] + (hashes,)
    return attachments


@artifact_processor
def facebook_messenger_media_bank(context):
    data_headers = (
        ("Message Timestamp", "datetime"),
        ("Media", "media"),
        "File Name",
        "File Size",
        "Name Hash Matches Content",
        "Linked By",
        "Attachment PK",
        "Attachment MIME Type",
        "Attachment Size",
        "Thread Participant IDs",
        "Sender ID",
        "Account ID",
        "Source File",
    )

    media_files = sorted(
        media_file for media_file in _media_files(context)
        if "/lightspeed-TAMStorage/media_bank/" in media_file.replace("\\", "/")
    )
    if not media_files:
        return data_headers, [], ""

    # The stores a media bank file can be linked from: the lightspeed copy in the same
    # container. The Facebook app's cask copy is in another container and is never read here.
    stores = {}
    for file_found in _database_files_with_table(context, CLIENT_ATTACHMENTS):
        container = _media_container(file_found)
        if container is None:
            continue
        has_transport_contacts = does_table_exist_in_db(file_found, FB_TRANSPORT_CONTACTS)
        attachments = _attachment_links(file_found, has_transport_contacts)
        # Reverse maps, built once per store, so each file is a lookup rather than a scan.
        by_path = {}
        for attachment_pk, keys in _store_keys(file_found).items():
            for _token, path in keys:
                if attachment_pk not in by_path.setdefault(path, []):
                    by_path[path].append(attachment_pk)
        by_hash = {}
        for attachment_pk, values in attachments.items():
            for hash_value, basis in values[5]:
                if (attachment_pk, basis) not in by_hash.setdefault(hash_value, []):
                    by_hash[hash_value].append((attachment_pk, basis))
        stores.setdefault(container, []).append({
            "file": file_found,
            "account": _account_of(file_found),
            "attachments": attachments,
            "by_path": by_path,
            "by_hash": by_hash,
            "participants": _thread_participants(file_found, has_transport_contacts),
        })

    data_list = []
    used_stores = []
    for media_file in media_files:
        normalized = media_file.replace("\\", "/")
        container, persisted_path = normalized.rsplit(_TAM_STORAGE, 1)
        file_name = persisted_path.rsplit("/", 1)[-1]
        account = _media_bank_account(persisted_path) or ""
        name_hash = _name_hash(file_name)
        content_hash, file_size = _sha256_and_size(media_file)
        matches = ""
        if name_hash:
            matches = "Yes" if content_hash == name_hash else "No"
        media_item = check_in_media(media_file, file_name) or ""
        source = context.get_relative_path(media_file)

        links = []
        for store in stores.get(container, []):
            linked = {}
            # A store key records the whole path, account folder included.
            for attachment_pk in store["by_path"].get(persisted_path, []):
                linked.setdefault(attachment_pk, []).append("store key persisted_path")
            # A hash names no folder, so it links only within the store's own account.
            if name_hash and store["account"] == account:
                for attachment_pk, basis in store["by_hash"].get(name_hash, []):
                    if basis not in linked.setdefault(attachment_pk, []):
                        linked[attachment_pk].append(basis)
            for attachment_pk, basis in linked.items():
                links.append((store, attachment_pk, "; ".join(basis)))

        if not links:
            data_list.append((
                "", media_item, file_name, file_size, matches, "", "", "", "", "", "",
                account, source,
            ))
            continue
        for store, attachment_pk, basis in links:
            if store["file"] not in used_stores:
                used_stores.append(store["file"])
            values = store["attachments"].get(attachment_pk)
            mime_type, size, message_ts, thread_pk, sender_id = (
                values[:5] if values else ("", "", "", None, "")
            )
            timestamp = ""
            if isinstance(message_ts, int) and message_ts > 0:
                timestamp = convert_unix_ts_to_utc(message_ts)
            data_list.append((
                timestamp, media_item, file_name, file_size, matches, basis, attachment_pk,
                mime_type or "", size if size is not None else "",
                store["participants"].get(thread_pk, "") if thread_pk is not None else "",
                sender_id if sender_id is not None else "", account, source,
            ))

    return data_headers, data_list, _source_path(context, media_files + used_stores)


DELETED_MESSAGES = "local_message_persistence_store_deleted_messages"
_REVERB_DB_NAME = re.compile(r"^reverb_db_(\d+)\.db$")


def _positive_ms(value):
    """A positive integer millisecond time, else blank, so a zero or negative value is
    never converted to a date."""
    return value if isinstance(value, int) and value > 0 else ""


def _deleted_messages_query(file_found):
    optional = {
        name: name if does_column_exist_in_db(file_found, DELETED_MESSAGES, name) else "NULL"
        for name in ("toplevel_offline_threading_id", "supplemental_key",
                     "deletion_message_payload")
    }
    return f"""
        SELECT deletion_timestamp_ms, message_timestamp_ms, thread_id, offline_threading_id,
            deletion_offline_threading_id, {optional['toplevel_offline_threading_id']},
            {optional['supplemental_key']}, is_local_only_message,
            length(deleted_message_payload), length({optional['deletion_message_payload']})
        FROM {DELETED_MESSAGES}
        ORDER BY deletion_timestamp_ms, pk
    """


@artifact_processor
def facebook_messenger_deleted_messages(context):
    data_headers = (
        ("Deletion Timestamp", "datetime"),
        ("Message Timestamp", "datetime"),
        "Account ID",
        "Thread ID",
        "Offline Threading ID",
        "Deletion Offline Threading ID",
        "Top-level Offline Threading ID",
        "Supplemental Key",
        "Local Only (as stored)",
        ("Deleted Message Payload Size", "number"),
        ("Deletion Message Payload Size", "number"),
        "Source File",
    )
    data_list = []
    accounts = {}
    files_found = []
    for file_found in context.get_files_found():
        match = _REVERB_DB_NAME.match(Path(str(file_found)).name)
        if not match or not does_table_exist_in_db(file_found, DELETED_MESSAGES):
            continue
        files_found.append(file_found)
        relative_source = context.get_relative_path(file_found)
        account = match.group(1)
        accounts[relative_source] = account
        for record in get_sqlite_db_records(file_found, _deleted_messages_query(file_found)):
            data_list.append((
                _positive_ms(record[0]),
                _positive_ms(record[1]),
                account,
            ) + tuple("" if value is None else value if isinstance(value, int) else str(value)
                      for value in record[2:]) + (relative_source,))

    # The two times are compared allowing for a copy that keeps them only to the second.
    merged = _merge_across_copies(data_list, accounts, times=(0, 1))
    merged = [
        (_ms_to_utc(row[0]), _ms_to_utc(row[1])) + row[2:] for row in merged
    ]
    return data_headers, merged, _source_path(context, files_found)


@artifact_processor
def facebookMessengerSecretConversations(context):
    data_list = []

    database_files_found = _database_files_with_table(context, SECURE_MESSAGES)
    source_path = _source_path(context, database_files_found)

    data_headers = (
        ("Timestamp", "datetime"),
        "Thread Key",
        "Sender Name",
        "Message (Encrypted)",
        "Attachment (Encrypted)",
        "Source File",
    )

    query = """
    SELECT
        secure_messages.timestamp_ms,
        secure_messages.thread_key,
        contacts.name,
        secure_messages.text,
        secure_messages.secure_message_attachments_encrypted
    FROM secure_messages
    LEFT JOIN contacts
        ON secure_messages.sender_id = contacts.id
    """

    if database_files_found:
        for file_found in database_files_found:
            db_records = get_sqlite_db_records(file_found, query)
            for record in db_records:
                timestamp = ""
                thread_key = ""
                sender_name = ""
                message = ""
                attachment = ""

                if record[0] > 0:
                    timestamp = convert_unix_ts_to_utc(record[0])
                else:
                    timestamp = record[0]

                thread_key = record[1]
                sender_name = record[2]
                message = record[3]
                attachment = record[4]

                data_list.append(
                    (
                        timestamp,
                        thread_key,
                        sender_name,
                        message,
                        attachment,
                        context.get_relative_path(file_found),
                    )
                )

        return data_headers, _merge_duplicate_records(data_list), source_path
    else:
        return data_headers, _merge_duplicate_records(data_list), source_path


@artifact_processor
def facebookMessengerConversationGroups(context):
    data_list = []

    database_files_found = _database_files_with_view(context, THREAD_PARTICIPANT_DETAIL)
    source_path = _source_path(context, database_files_found)

    data_headers = (
        ("Timestamp (Last Activity)", "datetime"),
        "Thread Key",
        "Thread Participants",
        "Source File",
    )

    query = """
    SELECT
        threads.last_activity_timestamp_ms,
        thread_participant_detail.thread_key,
        group_concat(thread_participant_detail.name, ';') 
    FROM thread_participant_detail
    JOIN threads
        ON threads.thread_key = thread_participant_detail.thread_key
    GROUP BY thread_participant_detail.thread_key
    """

    if database_files_found:
        for file_found in database_files_found:
            db_records = get_sqlite_db_records(file_found, query)
            for record in db_records:
                timestamp = ""
                thread_key = ""
                thread_participants = ""

                if record[0] > 0:
                    timestamp = convert_unix_ts_to_utc(record[0])
                else:
                    timestamp = record[0]

                thread_key = record[1]
                thread_participants = record[2]

                data_list.append(
                    (
                        timestamp,
                        thread_key,
                        thread_participants,
                        context.get_relative_path(file_found),
                    )
                )

        return data_headers, _merge_duplicate_records(data_list), source_path
    else:
        return data_headers, _merge_duplicate_records(data_list), source_path


@artifact_processor
def facebookMessengerContacts(context):
    data_list = []

    database_files_found = _database_files_with_table(context, CONTACTS)
    source_path = _source_path(context, database_files_found)

    data_headers = (
        "User ID",
        "Username",
        "Normalized Username",
        "Profile Pic URL",
        "Is App User",
        "Source File",
    )

    query = """
    SELECT
        id,
        name,
        normalized_name_for_search,
        profile_picture_url,
        CASE is_messenger_user
            WHEN 0 THEN ''
            WHEN 1 THEN 'Yes'
        END AS is_messenger_user
    FROM contacts
    """

    if database_files_found:
        for file_found in database_files_found:
            db_records = get_sqlite_db_records(file_found, query)
            for record in db_records:
                user_id = ""
                contact_name = ""
                normalized_contact_name = ""
                profile_picture_url = ""
                is_app_user = ""

                user_id = record[0]
                contact_name = record[1]
                normalized_contact_name = record[2]
                profile_picture_url = record[3]
                is_app_user = record[4]

                data_list.append(
                    (
                        user_id,
                        contact_name,
                        normalized_contact_name,
                        profile_picture_url,
                        is_app_user,
                        context.get_relative_path(file_found),
                    )
                )

        return data_headers, _merge_duplicate_records(data_list), source_path
    else:
        return data_headers, _merge_duplicate_records(data_list), source_path
