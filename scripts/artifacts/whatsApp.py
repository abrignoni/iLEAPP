__artifacts_v2__ = {
    'whatsAppCallHistory': {
        'name': 'WhatsApp - Call History',
        'description': 'Extract call history from WhatsApp',
        'author': '@Vinceckert',
        'creation_date': '2024-05-31',
        'last_update_date': '2026-09-11',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "The ZOUTCOME values 0, 1 and 4 are labelled Ended, Missed and Rejected; that "
                 "mapping has no vendor source and no recorded count, and unrecognized values are "
                 "reported as stored. Incoming (as stored), Video Call, Missed and Missed Reason "
                 "come from the ZWAAGGREGATECALLEVENT row this call belongs to, joined on the "
                 "call's own Z1CALLEVENTS, which the artifact also reports as Aggregate Event ID. "
                 "That row is per group of calls rather than per call: 2 aggregates across the "
                 "tested images covered more than one call, so where two rows share an Aggregate "
                 "Event ID those four columns describe the group and not the individual call. "
                 "Video Call and Missed are the ZVIDEO and ZMISSED booleans rendered Yes and No; "
                 "across the 20 rows of the 5 tested images that hold any, Video Call was Yes on "
                 "12 and Missed was Yes on 4. Missed Reason is reported as stored: the only value "
                 "held is 1, and nothing available defines it. Incoming (as stored) is the app's "
                 "own ZINCOMING flag and Direction beside it is set by this module: Incoming when "
                 "the stored group call creator JID equals the row's participant JID, Outgoing "
                 "when both are present and differ, blank where no creator is stored, and the "
                 "stored creator value where the participant JID is absent. So the two are "
                 "independent readings of the same thing: they agreed on all 16 rows where both "
                 "are present and disagreed on none. On the iOS 14.3 image Direction is blank on "
                 "every row because that release has no group call creator column, and the stored "
                 "flag fills in there. Bytes Sent and Bytes Received are the call's own byte "
                 "counts. Call ID is the call's ZCALLIDSTRING and was present on 14 of the 20 "
                 "rows; the column is absent from the database on the iOS 17.1 and 14.3 images. "
                 "Group JID held no value on any row of any tested image; the column is kept "
                 "because the database declares it. The file also holds ZWAJOINABLECALLEVENT, "
                 "present and empty on every tested image, and ZWAUPCOMINGCALLEVENT, present and "
                 "empty on all but the iOS 14.3 image, which does not have it; neither is read. "
                 "Ending Timestamp is the start plus the stored duration, so it equals Starting "
                 "Timestamp on a call of no duration: 7 of the 20 rows have a duration of "
                 "00:00:00 and those are exactly the rows where the two timestamps are equal, and "
                 "exactly the rows whose Disconnected cause reads Missed. Contact Fullname and "
                 "Phone Number come from the separate address book database and were filled on 12 "
                 "of the 20 rows, blank where the participant has no entry there. Contact ID is "
                 "the ZJIDSTRING of a participant record paired with the call where the call's "
                 "Z1CALLEVENTS equals the participant's Z1PARTICIPANTS. Which records those two "
                 "keys point at was not read from the Core Data model, so where one aggregate "
                 "covers more than one call a row is not shown to be one call with one party. The "
                 "same value can repeat across rows: it held a single value on the 2 rows of the "
                 "iOS 17.1 image and on the 4 rows of the iOS 14.3 image.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/CallHistory.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/ContactsV2.sqlite*',
        ),
        'output_types': 'standard',
        'artifact_icon': 'user',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | net.whatsapp.WhatsApp | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 1 row',
            'felix_ios17': 'iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 0 rows',
            'fsfull002_ios17': 'iOS 17.1 | WhatsApp Messenger 23.8.78 | 2 rows',
            'hc_ios18_7': 'iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 0 rows',
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 8 rows',
            'otto_ios17': 'iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 5 rows',
            'abe_ios16': 'iOS 16.5 | WhatsApp Messenger 23.11.80 | 0 rows',
            'felix23_ios16': 'iOS 16.5 | WhatsApp Messenger 23.12.76 | 0 rows',
            'hickman_ios13': 'iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 0 rows',
            'hickman_ios14': 'iOS 14.3 | WhatsApp Messenger 2.21.20 | 4 rows',
            'magnet_ios16': 'iOS 16.1.1 | WhatsApp Messenger 22.23.77 | 0 rows',
        },
    },
    'whatsAppMessages': {
        'name': 'WhatsApp - Messages',
        'description': 'Extract WhatsApp messages',
        'author': '@AlexisBrignoni, Codex, @G33KF, Claude, @Maxitelmo',
        'creation_date': '2021-03-26',
        'last_update_date': '2026-12-20',
        'requirements': '',
        'category': 'Messaging',
        'notes': "Metadata Field 17, Metadata Field 21 and field 5 (see Quoted Message below) are read "
                 "off the ZMETADATA protobuf wire "
                 "format by a reader that decodes those fields and skips every other field by the "
                 "length its wire type gives, so a blob it cannot walk yields what was read before that "
                 "point and does not stop the artifact. A ZMETADATA value stored as text or a number, "
                 "which SQLite permits, yields blank Metadata columns for that row; no tested image "
                 "holds one, so that branch is exercised by constructed input. Field 17 is taken as a "
                 "varint and Fields 21 and 5 as UTF-8 strings; the forward count and forwarder labels are "
                 "observed and have no vendor source. On 9 of the tested images, 1,354 media item rows "
                 "carry a metadata blob; Field 17 was present on 2 of them, both on the iOS 17.5.1 "
                 "image, and Field 21 on none of them, so the forwarder column is exercised by "
                 "constructed input and not by any tested image. Its ContactsV2 lookup is not exercised. "
                 "Where Field 21 is present, the ContactsV2.sqlite in the same folder as ChatStorage.sqlite "
                 "is read once per database and the matching contact's full name and phone number are shown beside the ID. Coordinates are "
                 "emitted only for rows whose ZMESSAGETYPE is 5; the ZMESSAGETYPE value mapping is not "
                 "sourced. Local User or Chat Name is the literal Local User where ZISFROMME is 1 and "
                 "otherwise the chat's ZPARTNERNAME, the same value shown as Chat Name, so on a "
                 "row of a group chat whose ZISFROMME is not 1 it is the name of the chat and not the member who sent "
                 "the message. From ID is the stored ZFROMJID, including NULL. On the tested images From "
                 "ID on a row of a group chat whose ZISFROMME is not 1 was a JID ending in @g.us. It equalled Chat ID "
                 "on 1,445 of 1,454 such rows and was a different @g.us JID on 9 rows of otto_ios17. On "
                 "hill_iphone15pro_ios26 it equalled Chat ID on all 65 such rows, and on "
                 "wilkerson_iphone16_ios26 on 61 of 62, the other being a different @g.us JID. "
                 "Sender ID is the ZMEMBERJID of the ZWAGROUPMEMBER row whose Z_PK equals the message's "
                 "ZGROUPMEMBER, and From ID where there is no such row or it holds no JID. That join was "
                 "not read from the Core Data model. On all 1,416 linked rows of otto_ios17 and abe_ios16 the "
                 "member row's ZCHATSESSION equals the message's. That the linked member is the sender "
                 "has no vendor source. On the tested images every linked row is Incoming and in a group "
                 "chat. Sender ID is the conversation view's sender column. On otto_ios17 1,414 of the "
                 "1,440 rows of its 11 group chats whose ZISFROMME is not 1 point to a member, all with a JID ending in "
                 "@s.whatsapp.net, and on abe_ios16 2 of 4 do. None of the 10 group rows whose ZISFROMME is not 1 on "
                 "iphone11_ios17 points to a member, so Sender ID shows the group's JID there. Sender ID "
                 "and From ID are identical on all rows of dexter_ios18, felix23_ios16, felix_ios17, "
                 "fsfull002_ios17, hc_ios18_7, hickman_ios13, hickman_ios14 and iphone11_ios17, where "
                 "ZGROUPMEMBER is NULL on every message. Group Sender Push Name is the ZPUSHNAME stored "
                 "for the member's JID in ZWAPROFILEPUSHNAME, and Group Sender Address Book Name is the "
                 "ZFULLNAME, in the ContactsV2.sqlite in the same folder as ChatStorage.sqlite (blank where "
                 "that folder has none), whose ZWHATSAPPID equals that JID. Where several contacts share "
                 "that ID the first one read is used. On the tested images that did not change a value. "
                 "Whose names these are is not established. On otto_ios17 Group Sender Push Name had a "
                 "value on 1,381 rows and Group Sender Address Book Name on 4, and on abe_ios16 both had "
                 "a value on 2 rows. On hill_iphone15pro_ios26 Group Sender Push Name had a value on 63 rows "
                 "and on wilkerson_iphone16_ios26 on 60, and Group Sender Address Book Name on none of "
                 "either. Neither has a value on any row of the other images. Sender ID, Chat ID and From ID show the JID as stored "
                 "on every row, including one ending in @lid. LID columns (added 2026-12-15; the last five "
                 "columns): where the Sender ID ends in @lid, Sender Phone Number (from LID) is the one phone "
                 "number LID.sqlite stores for that LID in ZWAPHONENUMBERLIDPAIR or ZWAZACCOUNT, read as "
                 "WhatsApp - LID Phone Numbers reads them, from the LID.sqlite in the same folder as "
                 "ChatStorage.sqlite. Sender Address Book Name (from LID) is the ZFULLNAME of the ContactsV2 "
                 "contact whose ZWHATSAPPID, up to the @, is that phone number. Where no phone number is "
                 "resolved, no contact has that ZWHATSAPPID, or that contact's ZFULLNAME is empty, it is the "
                 "ZFULLNAME of the contact whose ZLID is the LID. Where several contacts share that "
                 "ZWHATSAPPID or that ZLID, the last one read is used (Group Sender Address Book Name keeps "
                 "the first). Only the ContactsV2.sqlite in the same folder as ChatStorage.sqlite is read for "
                 "these columns; where that folder has none, both address book name columns are blank. Sender "
                 "Push Name (from LID) is the ChatStorage ZWAPROFILEPUSHNAME ZPUSHNAME stored for the JID "
                 "<phone number>@s.whatsapp.net, or for the LID JID where that has none. Where the Chat ID "
                 "ends in @lid, Chat Phone Number (from LID) and Chat Address "
                 "Book Name (from LID) are resolved the same way. The two phone number columns are blank where "
                 "that folder holds no LID.sqlite, the LID is on no row of either table, its only stored "
                 "ZPHONENUMBER is NULL or empty, or more than one distinct ZPHONENUMBER value is stored for it "
                 "across the two tables. A NULL or empty value beside a number counts as a second value. No "
                 "number is chosen. The "
                 "address book name and push name columns can still have a value then, from the contact whose "
                 "ZLID is the LID and from the push name stored for the LID JID. Whose names these are is not "
                 "established. Field mapped from a private sample. On hill_iphone15pro_ios26, 100 of 171 rows have "
                 "a Sender ID ending in @lid and 70 a Chat ID ending in @lid, and every one of them has a phone "
                 "number in the matching LID column; on wilkerson_iphone16_ios26 the counts are 83 and 38 of "
                 "135 rows, all resolved. The committed josh_ios15_ffs test case holds no LID.sqlite, and no "
                 "message row has a Sender ID or Chat ID ending in @lid, so every LID column is blank there. "
                 "Whether a stored mapping is the number the LID belonged to when "
                 "the message was sent is not established. Apart from the Sender ID fallback to From ID and the "
                 "Local User literal described above, no name or ownership is inferred. Direction is "
                 "Outgoing where ZISFROMME is 1 and Incoming where it is 0. It is blank on rows of "
                 "ZMESSAGETYPE 10 and 28, the rows System Event is filled on, whatever ZISFROMME holds: this "
                 "artifact treats those rows as events and not as messages sent or received, and there is no "
                 "vendor source for that. Rows of other types, including ZMESSAGETYPE 6, follow ZISFROMME. "
                 "No row of ZMESSAGETYPE 28 is on otto_ios17, dexter_ios18, hill_iphone15pro_ios26 or "
                 "josh_ios15_ffs, so that case is exercised by a unit test only. Direction is also blank where "
                 "ZISFROMME holds any other value; on otto_ios17 and dexter_ios18 ZISFROMME held only 0 or 1 "
                 "on the rows not of ZMESSAGETYPE 10 or 28. LAVA's conversation view shows every row that is "
                 "not Outgoing on the received side, blank rows included. "
                 "Message Type (as stored) is ZMESSAGETYPE; no source for its values is cited here. Local "
                 "Path To Media is ZMEDIALOCALPATH as stored, written whether or not the file was found in "
                 "the extraction, so a message whose attachment is missing still names it. Call ID is the "
                 "message's ZSTANZAID where it equals the ZCALLIDSTRING of a call in the CallHistory.sqlite "
                 "of the same folder. Call Result reads that call as Outgoing or Incoming (the message's "
                 "ZISFROMME), voice or video call (ZVIDEO of the call's ZWAAGGREGATECALLEVENT row, which "
                 "may cover more than one call), its ZOUTCOME and its duration. ZOUTCOME 1 is labelled Not "
                 "answered on an outgoing call and Missed on an incoming one, 0 Ended and 4 Rejected, "
                 "beside the stored value; there is no vendor source for these labels. WhatsApp - Call "
                 "History labels ZOUTCOME 1 Missed whatever the direction, so Not answered is a label of "
                 "this artifact only. The call match, its direction, ZVIDEO and outcome agreed with "
                 "another tool's reading of the same messages on a private sample. The CallHistory.sqlite "
                 "read is the one in ChatStorage.sqlite's own folder, and it is listed as a source where "
                 "a message matched one of its calls. Call ID is blank where that file is absent or has "
                 "no ZCALLIDSTRING column (fsfull002_ios17 and hickman_ios14). System Event is filled on "
                 "rows of ZMESSAGETYPE 10 and 28. Message retains any stored text. ZMESSAGETYPE 10 with "
                 "ZGROUPEVENTTYPE 2 reads End-to-end encryption notice, the event another tool showed for "
                 "such rows on a private sample. There is no vendor source for that label; ZGROUPEVENTTYPE "
                 "121 is labelled as described below, and other combinations are reported as stored. ZGROUPEVENTTYPE alone is not an event marker "
                 "(seen on a private sample). Quoted "
                 "Message and Quoted Sender use the same chat and match ZSTANZAID to field 5 of the reply's "
                 "ZWAMEDIAITEM.ZMETADATA (the reading of Whatsapp-Chat-Exporter). The report shows the quoted row's text, read as Message "
                 "reads it, or [message type N] when it has none, and Local User when it is from the device, else its Sender ID "
                 "or ZFROMJID. An unresolved quote shows the stanza id when the reply has no match "
                 "in that chat. Reactions: field 7 of the message's "
                 "ZWAMESSAGEINFO.ZRECEIPTINFO, read as WhatsApp - Message Reactions reads it, in reaction "
                 "time order, each as the reaction followed by the JID of entry 7.1 as stored (7.2 entries "
                 "carry none); an empty reaction is not listed. On josh_ios15_ffs (sample_data key "
                 "hickman_ios15) 5 rows have a System Event, 1 a quoted message, 1 reactions and 2 a "
                 "Local Path To Media, and no row matched a call; on iphone11_ios17 4 rows took a call "
                 "from CallHistory.sqlite. The other branches of these columns are exercised by synthetic "
                 "databases. Message on a row of ZMESSAGETYPE 19 that has no ZTEXT is the template body, read "
                 "as stored from ZWAMEDIAITEM.ZMETADATA field 24 -> 1, field 6. Field mapped from a private "
                 "sample, with no vendor source: on those rows ZTEXT was empty, field 6 held the body and each "
                 "field 8 a button, 8 -> 1 a quick reply (1 its text) and 8 -> 2 a URL button (1 its text, 2 "
                 "the URL); the rows read were notices from business accounts. Template Buttons (built from "
                 "metadata field 24, observed) is built by this artifact and is not text the app stored: one "
                 "line per button on those same rows, '[Button: text]' plus the URL for a URL button "
                 "('[Button]' when it has no text); the quick reply id is not shown, and a line break inside "
                 "a button text or URL is shown as \\n. Where the template ends inside a field, Template "
                 "Buttons shows what was read before that point and then '[metadata ends inside a field; "
                 "buttons may be missing]'; the body is kept, as stored. The title (field 2) was "
                 "empty on the rows read and is not read, and footers and call buttons were not seen, so "
                 "neither is read. A type 19 row whose blob lacks that layout keeps an empty Message and "
                 "Template Buttons. Quoted Message reads a quoted type 19 row the same way, so it shows the "
                 "template body rather than [message type 19]. Of the sample_data images only "
                 "josh_ios15_ffs (sample_data key hickman_ios15) was checked; it has no type 19 rows. Metadata Field 226 (scheduled time, observed), "
                 "Push Name Field 1 (written time, observed) and Scheduled (observed) are filled only on "
                 "outgoing rows that are not system rows and whose field 226 is read as described below. Field "
                 "mapped from a private sample, with no vendor source: while a message scheduled on the device "
                 "was pending, field 226 of its ZWAMEDIAITEM.ZMETADATA held the scheduled time in Unix seconds "
                 "and ZMESSAGEDATE the time it was written; once sent, field 226 was 0 and ZMESSAGEDATE the "
                 "scheduled time. Scheduled (observed) is Yes where field 226 is 0 or a Unix time above 10^9 "
                 "(2001-09-09) and at most 4102444800 (2100-01-01); any other value is not read, and Metadata "
                 "Field 226 shows the time only where it is above 0. On those rows field 1 of the base64 "
                 "protobuf in ZWAMESSAGE.ZPUSHNAME matched the time the message was written, and Push Name "
                 "Field 1 shows it where it is in the same range; on the 21 rows of josh_ios15_ffs whose ZISFROMME is not 1 "
                 "field 1 differed from ZMESSAGEDATE by up to about 400 days, so it is not read on other rows. "
                 "Each scheduled message, also one deleted before it was due that left no row of its own, had "
                 "a row of ZMESSAGETYPE 10 and ZGROUPEVENTTYPE 121 in the same chat, a few seconds from field "
                 "1; System Event labels those rows 'Message scheduled (observed)'. Their ZISFROMME was 0; "
                 "Direction is blank on them, as on every row of ZMESSAGETYPE 10 or 28. On "
                 "josh_ios15_ffs Metadata Field 226 (scheduled time, observed), Push Name Field 1 (written "
                 "time, observed) and Scheduled (observed) are blank on all 32 rows. A blank is not a finding "
                 "that a message was not scheduled: only field 226 is read, so a scheduled message whose media "
                 "item was lost, or one sent and then deleted for everyone, which lost it too, is not marked. "
                 "Not tested: the receiving side, groups, video, audio and documents, scheduling on WhatsApp "
                 "Business, the per-account container layout, a message due while the phone is offline, and "
                 "which app versions write field 226. Every ChatStorage.sqlite found that has a ZWAMESSAGE "
                 "table and is not in a container's Message folder (where a received document is kept) is "
                 "read (added 2026-12-20), one at a time, so where WhatsApp and WhatsApp Business each keep "
                 "a ChatStorage.sqlite in their own app group container, the rows of both are listed, "
                 "database by database in path order. CallHistory.sqlite, LID.sqlite and ContactsV2.sqlite "
                 "are read from the database's own folder only, and each is listed as a source where it "
                 "supplied a value; quoted messages and reactions come from the same database. Before this, "
                 "the first ContactsV2.sqlite found anywhere was read for the forwarder and Group Sender "
                 "Address Book Name, so where the database's folder has none those are now blank. App Group "
                 "ID is the container's app group identifier: the MCMMetadataIdentifier of the "
                 ".com.apple.mobile_container_manager.metadata.plist in the container folder (the folder "
                 "right under AppGroup), which is then listed as a source; where that gives none, a "
                 "container folder name that starts with group. and is not a UUID, as an iTunes backup "
                 "names the folder from its AppDomainGroup domain; blank where neither is found. On a full "
                 "file system with both apps reported in #3176, each container held that plist, with "
                 "group.net.whatsapp.WhatsApp.shared for WhatsApp and group.net.whatsapp.WhatsAppSMB.shared "
                 "for WhatsApp Business; no test image here holds both. Conversation Key is the container "
                 "folder name (a UUID in a full file system), then the database's folder within the "
                 "container where it is not the container itself, then / and the Chat ID, so the "
                 "conversation view keeps a chat of each database apart, also where two containers share "
                 "an app group. Where the Chat ID is blank, the Chat ID part is chat session and the row's "
                 "ZCHATSESSION, or nothing where that is blank too, so rows without a chat are not grouped "
                 "across databases. Attachment File and Thumb are the file in "
                 "the Message folder beside the database, which for a database at the container's root is "
                 "the container's (the stored path, as observed starting with Media/, is relative to it; "
                 "one starting with Message/ is read the same way); a database below the container's root "
                 "does not take a file from the root's Message folder; where it is not there, or the stored path leads out of "
                 "that folder, they are blank. Before this, every attachment was looked up by its stored "
                 "path anywhere in the extraction, so a file of another container could be attached. On "
                 "josh_ios15_ffs App Group ID is blank on all 32 rows, as its test case holds no metadata "
                 "plist, Attachment File and Thumb are blank on all 32 rows, as it holds no media files, "
                 "and Conversation Key starts with the container folder name. On a private sample with "
                 "both apps, its two databases placed in two containers by hand, the rows were those of "
                 "reading each database alone, apart from the attachments, which were not placed; 65 Chat "
                 "IDs were in both.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/ContactsV2.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/CallHistory.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/LID.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/.com.apple.mobile_container_manager.metadata.plist',
            '*/mobile/Containers/Shared/AppGroup/*/Message/Media/*/*/*/*'),
        'output_types': 'all',
        'artifact_icon': 'message',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | net.whatsapp.WhatsApp | 0 rows',
            'dexter_ios18': 'iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 77 rows',
            'felix_ios17': 'iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 4 rows',
            'fsfull002_ios17': 'iOS 17.1 | WhatsApp Messenger 23.8.78 | 33 rows',
            'hc_ios18_7': 'iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 15 rows',
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 60 rows',
            'otto_ios17': 'iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1803 rows',
            'abe_ios16': 'iOS 16.5 | WhatsApp Messenger 23.11.80 | 63 rows',
            'felix23_ios16': 'iOS 16.5 | WhatsApp Messenger 23.12.76 | 10 rows',
            'hickman_ios13': 'iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 12 rows',
            'hickman_ios14': 'iOS 14.3 | WhatsApp Messenger 2.21.20 | 17 rows',
            'hickman_ios15': 'iOS 15.3.1 | 32 rows',
            'magnet_ios16': 'iOS 16.1.1 | WhatsApp Messenger 22.23.77 | 0 rows',
            'hill_iphone15pro_ios26': 'iOS 26.3.1 | WhatsApp Messenger 26.38.74 | 171 rows',
            'wilkerson_iphone16_ios26': 'iOS 26.5.2 | WhatsApp Messenger 26.39.75 | 135 rows',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Conversation Key',
                'conversationLabelColumn': 'Chat Name',
                'textColumn': 'Message',
                'directionColumn': 'Direction',
                'directionSentValue': 'Outgoing',
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender ID',
                'mediaColumn': 'Attachment File'
            }
        },
    },
    'whatsAppContacts': {
        'name': 'WhatsApp - Contacts',
        'description': "Contact rows from the ZWAADDRESSBOOKCONTACT table of WhatsApp "
                       "ContactsV2.sqlite, with name, about text, phone number and WhatsApp ID as "
                       "stored",
        'author': '@AlexisBrignoni',
        'creation_date': '2021-03-26',
        'last_update_date': '2026-12-08',
        'requirements': '',
        'category': 'Messaging',
        'notes': 'About Text Timestamp is ZABOUTTIMESTAMP read as seconds from 2001-01-01 UTC. '
                 'It is blank where the stored value is NULL, 0 or -978307200. -978307200 would '
                 'read as 1970-01-01 00:00:00 UTC (Unix time 0). On the 8 sample_data images that '
                 'store it (21 rows), ZABOUTTEXT is NULL on every such row, and what the value '
                 'records is not established. No stored 0 was seen on the sample_data images.',
        'paths': ('*/mobile/Containers/Shared/AppGroup/*/ContactsV2.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'users',
        'sample_data': {
            'ctf2020_ios12': 'iOS 12.4 | net.whatsapp.WhatsApp | 21 rows',
            'dexter_ios18': 'iOS 18.3.2 | WhatsApp Messenger 25.26.72 | 10 rows',
            'felix_ios17': 'iOS 17.6.1 | WhatsApp Messenger 24.17.78 | 7 rows',
            'fsfull002_ios17': 'iOS 17.1 | WhatsApp Messenger 23.8.78 | 6 rows',
            'hc_ios18_7': 'iOS 18.7.8 | WhatsApp Messenger 26.14.76 | 2 rows',
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 12 rows',
            'otto_ios17': 'iOS 17.5.1 | WhatsApp Messenger 24.13.79 | 1017 rows',
            'abe_ios16': 'iOS 16.5 | WhatsApp Messenger 23.11.80 | 582 rows',
            'felix23_ios16': 'iOS 16.5 | WhatsApp Messenger 23.12.76 | 6 rows',
            'hickman_ios13': 'iOS 13.3.1 | WhatsApp Messenger 2.20.31 | 3 rows',
            'hickman_ios14': 'iOS 14.3 | WhatsApp Messenger 2.21.20 | 5 rows',
            'magnet_ios16': 'iOS 16.1.1 | WhatsApp Messenger 22.23.77 | 0 rows',
        }
    },
    'whatsAppProfilePhotos': {
        'name': 'WhatsApp - Profile Photos',
        'description': 'Profile pictures cached by WhatsApp and the recorded identifiers where available',
        'author': '@G33KF, Claude, @AlexisBrignoni, Codex',
        'creation_date': '2026-11-27',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Messaging',
        'notes': "One row per picture in Media/Profile of an app group container that also holds "
                 "ChatStorage.sqlite. The report prefers the full photo (.jpg) over the thumbnail (.thumb). "
                 "User ID (file name) is the numeric part before the dash in <user>-<picture id>. "
                 "JID comes only from ZWAPROFILEPICTUREITEM.ZJID where ZPATH names the picture. "
                 "Kind uses the recorded JID domain. Without a mapping the JID stays blank and Kind is "
                 "Unknown. The local account label for Photo.jpg is inferred from the file name. "
                 "Pictures for the same user appear with the highest picture id first. These files may be "
                 "cached copies. A photo changed or removed later may still be here. On iphone11_ios17 "
                 "51 files give 49 rows, 4 of them with a JID from ZWAPROFILEPICTUREITEM.",
        'paths': (
            '*/mobile/Containers/Shared/AppGroup/*/ChatStorage.sqlite*',
            '*/mobile/Containers/Shared/AppGroup/*/Media/Profile/*'),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'image',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | WhatsApp Messenger 24.15.1 | 49 rows',
        },
    },
}


import base64
import binascii
import os
import re
from pathlib import Path
from google.protobuf.message import DecodeError
from scripts.blackboxprotobuf.lib.types.varint import decode_varint
from scripts.ilapfuncs import (
    artifact_processor,
    get_file_path, get_plist_file_content,
    get_sqlite_db_records, null_absent_columns,
    attach_sqlite_db_readonly, does_column_exist_in_db, does_table_exist_in_db,
    check_in_media,
    convert_cocoa_core_data_ts_to_utc, convert_unix_ts_to_utc
)
# the ZRECEIPTINFO reader of WhatsApp - Message Reactions, so both artifacts read the blob the same way
from scripts.artifacts.whatsAppExtended import _entries, _iter_field7, _text as _receipt_text, _ts_ms
# the System Event labels, shared with WhatsApp - Group Events
from scripts.artifacts.whatsAppExtended import _SYSTEM_EVENTS
# the LID.sqlite and ContactsV2 reader of WhatsApp - LID Phone Numbers, so both artifacts read the mapping alike
from scripts.artifacts.whatsAppLID import _Lid, _text as _lid_text

# ZABOUTTIMESTAMP value that reads as Unix time 0 (1970-01-01 00:00:00 UTC) in seconds from
# 2001-01-01. On the 8 sample_data images that store it (21 rows), ZABOUTTEXT is NULL on each.
ABOUT_TS_UNIX_EPOCH = -978307200


def _fields(blob, cut=None):
    """Yield (field number, wire type, value) for each top-level field of a protobuf blob.

    A varint value is the decoded integer and a length-delimited value is its bytes;
    fixed 64 and 32 bit values are skipped by their length and yield None. A blob that
    ends inside a field, or that reaches a wire type this reader does not walk
    (groups, or an invalid value), stops the walk after the fields read before that
    point. A value that is not a blob yields nothing: SQLite does not enforce column
    types, so ZMETADATA can hold text or a number. Where the walk stops before the end
    of a blob, True is appended to cut, if given, so a caller can tell a cut blob from
    one read to its end.
    Wire format: https://protobuf.dev/programming-guides/encoding/
    """
    if not isinstance(blob, (bytes, bytearray)):
        return
    stopped = cut.append if cut is not None else lambda _flag: None
    pos = 0
    end = len(blob)
    try:
        while pos < end:
            tag, pos = decode_varint(blob, pos)
            field, wire = tag >> 3, tag & 7
            if wire == 0:
                value, pos = decode_varint(blob, pos)
            elif wire == 1:
                value, pos = None, pos + 8
                if pos > end:
                    stopped(True)
                    return
            elif wire == 2:
                length, pos = decode_varint(blob, pos)
                if length < 0 or pos + length > end:
                    stopped(True)
                    return
                value, pos = bytes(blob[pos:pos + length]), pos + length
            elif wire == 5:
                value, pos = None, pos + 4
                if pos > end:
                    stopped(True)
                    return
            else:
                stopped(True)
                return
            yield field, wire, value
    except (DecodeError, IndexError):
        stopped(True)  # Keep complete fields preceding an unreadable varint.


def _read_metadata_fields(blob):
    """Read fields 17, 21 and 5 off a ZMETADATA blob's protobuf wire format.

    Only the three fields the artifact reports are decoded; every other field is
    skipped by the length its wire type gives (see _fields), so the cost is one pass
    over the blob and nothing is guessed. Field 17 is taken as a varint and fields
    21 and 5 as UTF-8 strings, the shapes observed on the tested images. A blob that
    cannot be walked to its end yields whatever was read before that point, and a
    value that is not a blob yields nothing, so the row keeps blank forward columns
    instead of the artifact stopping.
    """
    count = ''
    forwarder = ''
    quoted = ''
    for field, wire, value in _fields(blob):
        if wire == 0 and field == 17:
            count = str(value)
        elif wire == 2 and field in (21, 5):
            try:
                text = value.decode('utf-8')
            except UnicodeDecodeError:
                text = ''
            if field == 21:
                forwarder = text
            else:
                quoted = text
    return count, forwarder, quoted


def _read_forward_fields(blob):
    """(field 17, field 21) of a ZMETADATA blob."""
    return _read_metadata_fields(blob)[:2]


def _utf8(value):
    try:
        return value.decode('utf-8')
    except UnicodeDecodeError:
        return ''


# Template Buttons line for a template blob that ends inside a field: what was read before
# that point is shown, and this says that more may have been stored.
_TEMPLATE_CUT = '[metadata ends inside a field; buttons may be missing]'


def _one_line(text):
    """A button text or URL on one line: a stored line break is shown as \\n or \\r, so each
    line of Template Buttons stays one button."""
    return text.replace('\r', '\\r').replace('\n', '\\n')


def _template(blob):
    """(body, buttons) of a ZMESSAGETYPE 19 row from ZMETADATA field 24 -> 1.

    Read as observed on a private sample (no vendor source): field 6 holds the body
    and each field 8 one button, where 8 -> 1 is a quick reply button (1 = text) and
    8 -> 2 a URL button (1 = text, 2 = URL). The body is returned as stored. The
    buttons are built by this artifact, one line per button: '[Button: text]', plus
    the URL for a URL button ('[Button]' when it has no text); the quick reply id is
    not shown. Other fields of the template, the title (2) among them, are not read:
    the title was empty on every observed row. The first field 24 that has a field 1
    is read, and in it the first field 6. A blob without that layout, or one that
    cannot be walked, yields ('', '').
    """
    template = None
    for field, wire, value in _fields(blob):
        if field == 24 and wire == 2:
            container_cut = []
            template = next((v for f, w, v in _fields(value, container_cut) if f == 1 and w == 2), None)
            if template is not None:
                break
    if template is None:
        return '', ''
    cut = container_cut
    body = None
    buttons = []
    for field, wire, value in _fields(template, cut):
        if wire != 2:
            continue
        if field == 6 and body is None:
            body = _utf8(value)
        elif field == 8:
            for kind, kind_wire, button in _fields(value, cut):
                if kind not in (1, 2) or kind_wire != 2:
                    continue
                parts = {}
                for f, w, v in _fields(button, cut):
                    if w == 2 and f in (1, 2) and f not in parts:
                        parts[f] = _one_line(_utf8(v))
                label = parts.get(1, '')
                url = parts.get(2, '') if kind == 2 else ''
                if label or url:
                    line = f'[Button: {label}]' if label else '[Button]'
                    buttons.append(f'{line} {url}' if url else line)
    if cut:
        buttons.append(_TEMPLATE_CUT)
    return body or '', '\n'.join(buttons)


def _is_template(message_type, text):
    """True for a row whose text is read from field 24: ZMESSAGETYPE 19 with no ZTEXT."""
    return message_type == 19 and not text


def _message_text(text, message_type, metadata):
    """ZTEXT, or on a ZMESSAGETYPE 19 row without ZTEXT the template body from ZMETADATA
    field 24 (see _template). Used for Message and for Quoted Message."""
    if not _is_template(message_type, text):
        return text
    return _template(metadata)[0] or text


def _varint_field(blob, number):
    """The last varint value of a top-level field of a protobuf blob, None where it is absent."""
    found = None
    for field, wire, value in _fields(blob):
        if field == number and wire == 0:
            found = value
    return found


# Scheduled messages, mapped from a private sample with no vendor source: while a message
# scheduled on the device was pending, field 226 of its ZWAMEDIAITEM.ZMETADATA held the scheduled
# time in Unix seconds, and 0 once it was sent; on the scheduled rows, ZWAMESSAGE.ZPUSHNAME held a
# base64 protobuf whose field 1 matched the time the message was written. After sending,
# ZMESSAGEDATE was the scheduled time.
_SCHEDULED_FIELD = 226
_UNIX_TIME_FLOOR = 10 ** 9             # 2001-09-09; a field 1 or 226 at or below it is not read as a time
_UNIX_TIME_CEILING = 4102444800        # 2100-01-01, the largest value read as a time


def _plausible_time(value):
    """True for a Unix time above _UNIX_TIME_FLOOR and at most _UNIX_TIME_CEILING."""
    return value is not None and _UNIX_TIME_FLOOR < value <= _UNIX_TIME_CEILING


def _written_at(push_name):
    """Field 1 of a base64 protobuf ZPUSHNAME, in Unix seconds; None where it is not one, or where
    it is not a plausible time (a short plain name can decode as base64)."""
    if not isinstance(push_name, str) or not push_name:
        return None
    try:
        raw = base64.b64decode(push_name, validate=True)
    except (binascii.Error, ValueError):
        return None
    value = _varint_field(raw, 1)
    return value if _plausible_time(value) else None


def _field_226(value):
    """A field 226 value read as a marker: 0 (observed once the message was sent) or a plausible
    Unix time; None where it is absent or holds any other value."""
    return value if value == 0 or _plausible_time(value) else None


def _scheduled(record):
    """(Scheduled (observed), field 226 time, field 1 time) of a row: filled only on an outgoing row
    that is not a system row and whose field 226 is read as a marker (see _field_226), blank on
    every other row."""
    if record['ZISFROMME'] != 1 or record['ZMESSAGETYPE'] in _SYSTEM_TYPES:
        return '', '', ''
    field_226 = _field_226(_varint_field(record['ZMETADATA'], _SCHEDULED_FIELD))
    if field_226 is None:
        return '', '', ''
    written = _written_at(record['MESSAGEPUSHNAME'])
    return ('Yes', convert_unix_ts_to_utc(field_226) if field_226 else '',
            convert_unix_ts_to_utc(written) if written is not None else '')


def _reactions(chat_db):
    """{ZWAMESSAGEINFO.Z_PK: 'reaction jid; reaction'} from field 7 of ZRECEIPTINFO, in reaction time
    order. Field 7.1 entries carry a JID, written as stored; 7.2 entries carry none. An empty one is not
    listed."""
    found = {}
    for sub, record in _iter_field7(chat_db):
        for key, jid_key, reaction_key, time_key in (('1', '2', '3', '4'), ('2', None, '2', '3')):
            for entry in _entries(sub.get(key)):
                if not isinstance(entry, dict):
                    continue
                reaction = _receipt_text(entry.get(reaction_key))
                if reaction:
                    jid = _receipt_text(entry.get(jid_key)) if jid_key else ''
                    found.setdefault(record['Z_PK'], []).append(
                        (str(_ts_ms(entry.get(time_key))), f'{reaction} {jid}'.strip()))
    return {pk: '; '.join(text for _, text in sorted(items, key=lambda item: item[0]))
            for pk, items in found.items()}


def _forwarder_contacts(contacts_db):
    """Map WhatsApp ID to (full name, phone number) from a ContactsV2.sqlite, read once per database."""
    contacts = {}
    if not contacts_db:
        return contacts
    query = 'SELECT ZWHATSAPPID, ZFULLNAME, ZPHONENUMBER FROM ZWAADDRESSBOOKCONTACT'
    for whatsapp_id, fullname, phone in get_sqlite_db_records(contacts_db, query):
        if whatsapp_id and whatsapp_id not in contacts:
            contacts[whatsapp_id] = (fullname, phone)
    return contacts



def _push_names(chat_db):
    """Map JID to ZPUSHNAME from ChatStorage's ZWAPROFILEPUSHNAME, when the table exists."""
    if not chat_db or not does_table_exist_in_db(chat_db, 'ZWAPROFILEPUSHNAME'):
        return {}
    return {jid: name or '' for jid, name in
            get_sqlite_db_records(chat_db, 'SELECT ZJID, ZPUSHNAME FROM ZWAPROFILEPUSHNAME') if jid}


def _resolve_lid(lid, push_names, jid):
    """(phone number, address book name, push name) for a JID ending in @lid, else three blanks.

    The phone number is the one LID.sqlite stores for the LID. The address book name is the contact whose
    ZWHATSAPPID is that number, else the contact whose ZLID is the LID. The push name is the one stored for the
    number's JID, else for the LID's own JID. A JID stored as something other than text is read as text."""
    jid = _lid_text(jid)
    bare, _, domain = jid.partition('@')
    if domain != 'lid' or not bare:
        return '', '', ''
    phone, _ = lid.phone(bare)
    book = (lid.book_by_phone.get(phone) if phone else '') or lid.book_by_lid.get(bare, '') or ''
    push = (push_names.get(f'{phone}@s.whatsapp.net') if phone else '') or push_names.get(jid, '') or ''
    return phone, book, push


def _stored(value):
    """A stored value as text, with an absent column and a stored null read the same way."""
    return '' if value is None else value


def _flag(value):
    """A stored boolean rendered Yes or No, blank where the column holds nothing."""
    if value is None:
        return ''
    return 'Yes' if value else 'No'


# The labels whatsAppCallHistory gives ZOUTCOME; no vendor source for them.
_CALL_OUTCOMES = {0: 'Ended', 1: 'Missed', 4: 'Rejected'}


def _beside(files_found, path, name):
    """The file called name found in path's own folder (its app group container), else ''."""
    if not path:
        return ''
    folder = os.path.dirname(str(path))
    return next((str(f) for f in files_found
                 if os.path.basename(str(f)) == name and os.path.dirname(str(f)) == folder), '')


def _calls_by_id(call_db):
    """CallHistory.sqlite calls by ZCALLIDSTRING: (ZOUTCOME, H:M:S, ZVIDEO of its aggregate row).
    Empty where the column is absent."""
    if not call_db or not does_column_exist_in_db(call_db, 'ZWACDCALLEVENT', 'ZCALLIDSTRING'):
        return {}
    video, join = 'NULL', ''
    if (
        does_column_exist_in_db(call_db, 'ZWAAGGREGATECALLEVENT', 'ZVIDEO')
        and does_column_exist_in_db(call_db, 'ZWACDCALLEVENT', 'Z1CALLEVENTS')
    ):
        video, join = 'a.ZVIDEO', 'LEFT JOIN ZWAAGGREGATECALLEVENT a ON a.Z_PK = e.Z1CALLEVENTS'
    # elapsed H:M:S whose hours go past 23; time(..., 'unixepoch') would wrap at a day
    seconds = 'CAST(e.ZDURATION AS INTEGER)'
    duration = (f"CASE WHEN e.ZDURATION IS NULL THEN NULL ELSE printf('%02d:%02d:%02d', {seconds} / 3600, "
                f"{seconds} % 3600 / 60, {seconds} % 60) END")
    query = f'''SELECT e.ZCALLIDSTRING, e.ZOUTCOME, {duration}, {video}
                FROM ZWACDCALLEVENT e {join}
                WHERE e.ZCALLIDSTRING IS NOT NULL AND e.ZCALLIDSTRING <> '' '''
    calls = {}
    for call_id, outcome, duration, is_video in get_sqlite_db_records(call_db, query):
        calls.setdefault(call_id, (outcome, duration, is_video))
    return calls


def _call_text(call, from_me):
    """'Outgoing voice call · Not answered (outcome 1) · 00:00:00' for a call matched to a message."""
    outcome, duration, is_video = call
    kind = {0: 'voice call', 1: 'video call'}.get(is_video, 'call')
    label = ('Not answered' if from_me else 'Missed') if outcome == 1 else _CALL_OUTCOMES.get(outcome)
    stored = '' if outcome is None else f'outcome {outcome}'
    parts = (f"{'Outgoing' if from_me else 'Incoming'} {kind}",
             f'{label} ({stored})' if label else stored, duration or '')
    return ' · '.join(p for p in parts if p)


_SYSTEM_TYPES = (10, 28)


def _direction(is_from_me, message_type):
    """Outgoing where ZISFROMME is 1, Incoming where it is 0. Blank on a row of a system type (treated
    as an event, not a message sent or received) and on any other ZISFROMME value."""
    if message_type in _SYSTEM_TYPES:
        return ''
    return {1: 'Outgoing', 0: 'Incoming'}.get(is_from_me, '')


def _system_event(message_type, event_type):
    if message_type not in _SYSTEM_TYPES:
        return ''
    return _SYSTEM_EVENTS.get((message_type, event_type)) or \
        f'message type {message_type}, event type {_stored(event_type)} (as stored)'

@artifact_processor
def whatsAppCallHistory(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'CallHistory.sqlite')
    contacts_db = get_file_path(files_found, 'ContactsV2.sqlite')

    data_list = []

    contact_info = '''
        ,base2.ZFULLNAME,
        base2.ZPHONENUMBER
    '''

    # LEFT JOIN on purpose: the address book is an enrichment, not a filter.
    # With INNER JOIN a call whose participant is not in ZWAADDRESSBOOKCONTACT
    # disappeared entirely (on the hickman_ios14 image all 4 calls were dropped
    # because the caller was not among the 5 stored contacts).
    tables_join = '''
    LEFT JOIN ContactsV2.ZWAADDRESSBOOKCONTACT base2 ON ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING = base2.ZWHATSAPPID
    '''

    # Older releases have no group-call creator column. The query is built here
    # rather than passed through null_absent_columns because the contacts branch
    # attaches a second database, which the helper's connection does not have, so
    # it cannot compile the statement to find out what is missing.
    creator = 'ZWACDCALLEVENT.ZGROUPCALLCREATORUSERJIDSTRING'
    if not does_column_exist_in_db(source_path, 'ZWACDCALLEVENT',
                                   'ZGROUPCALLCREATORUSERJIDSTRING'):
        creator = 'NULL'

    # The same file keeps an aggregate row per group of calls and several per-call
    # columns that older releases do not have. Each is resolved the same way, for
    # the same reason: the contacts branch attaches a second database, so
    # null_absent_columns cannot compile the statement to find out what is missing.
    def column(table, name):
        return f'{table}.{name}' if does_column_exist_in_db(source_path, table, name) else 'NULL'

    aggregate = 'ZWAAGGREGATECALLEVENT'
    has_aggregate = does_table_exist_in_db(source_path, aggregate)
    aggregate_columns = ', '.join(
        column(aggregate, name) if has_aggregate else 'NULL'
        for name in ('ZINCOMING', 'ZVIDEO', 'ZMISSED', 'ZMISSEDREASON'))
    event_columns = ', '.join(
        column('ZWACDCALLEVENT', name)
        for name in ('ZBYTESSENT', 'ZBYTESRECEIVED', 'ZCALLIDSTRING', 'ZGROUPJIDSTRING'))
    aggregate_join = (f'LEFT JOIN {aggregate} ON '
                      f'ZWACDCALLEVENT.Z1CALLEVENTS = {aggregate}.Z_PK' if has_aggregate else '')

    query = f'''
    SELECT
        ZWACDCALLEVENT.ZDATE,
        ZWACDCALLEVENT.ZDATE + ZWACDCALLEVENT.ZDURATION AS 'Datetime_end',
        time(ZWACDCALLEVENT.ZDURATION, 'unixepoch') AS 'Duration',
        CASE
            WHEN {creator} = ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING then 'Incoming'
            WHEN {creator} IS NOT NULL
                AND ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING IS NOT NULL THEN 'Outgoing'
            ELSE {creator}
        END Direction,
        CASE ZWACDCALLEVENT.ZOUTCOME
            WHEN 0 THEN 'Ended'
            WHEN 1 THEN 'Missed'
            WHEN 4 THEN 'Rejected'
            ELSE ZWACDCALLEVENT.ZOUTCOME
        END Disconnected_cause,
        ZWACDCALLEVENTPARTICIPANT.ZJIDSTRING as 'Contact ID',
        {aggregate_columns},
        {event_columns},
        ZWACDCALLEVENT.Z1CALLEVENTS
        {contact_info if contacts_db else ''}
    FROM ZWACDCALLEVENT, ZWACDCALLEVENTPARTICIPANT
    {aggregate_join}
    {tables_join if contacts_db else ''}
    WHERE ZWACDCALLEVENT.Z1CALLEVENTS = ZWACDCALLEVENTPARTICIPANT.Z1PARTICIPANTS
    '''
    data_headers = [
        ('Starting Timestamp', 'datetime'),
        ('Ending Timestamp', 'datetime'),
        'Duration H:M:S',
        'Direction',
        'Disconnected cause',
        'Contact ID',
        'Incoming (as stored)',
        'Video Call',
        'Missed',
        'Missed Reason (as stored)',
        'Bytes Sent',
        'Bytes Received',
        'Call ID',
        'Group JID',
        'Aggregate Event ID']

    if contacts_db:
        attach_query = attach_sqlite_db_readonly(contacts_db, 'ContactsV2')
        db_records = get_sqlite_db_records(source_path, query, attach_query)
        data_headers.extend(
            ['Contact Fullname', ('Phone Number', 'phonenumber')])
    else:
        db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

    for record in db_records:
        start_time = convert_cocoa_core_data_ts_to_utc(record[0])
        end_time = convert_cocoa_core_data_ts_to_utc(record[1])

        record_data = [
            start_time, end_time, record[2], record[3], record[4], record[5],
            _stored(record[6]), _flag(record[7]), _flag(record[8]), _stored(record[9]),
            _stored(record[10]), _stored(record[11]), _stored(record[12]), _stored(record[13]),
            _stored(record[14])]
        if contacts_db:
            record_data.extend([record[15], record[16]])
        data_list.append(
            tuple(record_data))

    data_headers = tuple(data_headers)
    return data_headers, data_list, source_path


@artifact_processor
def whatsAppContacts(context):
    files_found = context.get_files_found()
    source_path = get_file_path(files_found, 'ContactsV2.sqlite')
    data_list = []

    query = '''
    SELECT
        ZFULLNAME,
        ZABOUTTEXT,
        ZABOUTTIMESTAMP,
        ZPHONENUMBER,
        ZPHONENUMBERLABEL,
        ZWHATSAPPID,
        ZIDENTIFIER
    FROM ZWAADDRESSBOOKCONTACT
    '''

    data_headers = (
        ('About Text Timestamp', 'datetime'),
        'Fullname',
        'About Text',
        ('Phone Number', 'phonenumber'),
        'Phone Number Label',
        'Whatsapp ID',
        'Identifier')

    db_records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))

    for record in db_records:

        about_raw = record['ZABOUTTIMESTAMP']
        about_timestamp = None if about_raw in (0, ABOUT_TS_UNIX_EPOCH) \
            else convert_cocoa_core_data_ts_to_utc(about_raw)
        phone_number_label = record['ZPHONENUMBERLABEL']
        cleaned_label = phone_number_label.replace('_$!<', '').replace(
            '>!$_', '') if phone_number_label else ''

        data_list.append(
            (about_timestamp, record[0], record[1], record[3],
             cleaned_label, record[5], record[6]))

    return data_headers, data_list, source_path


_MCM_PLIST = '.com.apple.mobile_container_manager.metadata.plist'
_UUID_NAME = re.compile(r'^[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4}){3}-[0-9A-Fa-f]{12}$')
# the app group container folder a file sits in, in a path within the evidence
_CONTAINER = re.compile(r'((?:.*?/)?Containers/Shared/AppGroup/[^/]+)/')


def _norm(path):
    """A path compared by its parts: '/' and '\\' read alike, '.' segments dropped, case kept, as an
    iOS file system tells two names apart by case."""
    return os.path.normpath(str(path)).replace('\\', '/')


def _evidence_path(context, path):
    """The path of a file within the evidence, with '/'. The folders of the run are not in it, so a
    folder of the examiner's named like an app group container is never taken for one."""
    return _norm(context.get_relative_path(str(path)))


def _container(context, path):
    """The app group container folder a file sits in (the folder right under AppGroup, which the file may
    sit further below), as a path within the evidence; '' where it is in none."""
    match = _CONTAINER.match(_evidence_path(context, path))
    return match.group(1) if match else ''


def _database_container(context, chat_db):
    """_container of a ChatStorage.sqlite, or its own folder where its path within the evidence has no
    AppGroup folder, as when the input is that folder itself, so its messages are still read."""
    return _container(context, chat_db) or os.path.dirname(_evidence_path(context, chat_db))


def _app_group(context, files_found, container):
    """(identifier, source) of the app group container. The identifier is MCMMetadataIdentifier
    of the container's metadata plist, which is then the source. Where that gives none, a container
    folder name that starts with 'group.' and is not a UUID is taken, with no source of its own: an
    iTunes backup names the folder by its app group (from the AppDomainGroup domain), while a full file
    system names it by UUID. ('', '') where neither is found."""
    plist = next((f for f in files_found if os.path.basename(f) == _MCM_PLIST
                  and _evidence_path(context, f) == _norm(os.path.join(container, _MCM_PLIST))), '')
    if plist:
        content = get_plist_file_content(plist)
        identifier = content.get('MCMMetadataIdentifier') if isinstance(content, dict) else None
        if isinstance(identifier, str) and identifier:
            return identifier, plist
    folder = os.path.basename(container)
    if folder.startswith('group.') and not _UUID_NAME.match(folder):
        return folder, ''
    return '', ''


def _container_media(media_files, folder, stored):
    """The media reference of a ZMEDIALOCALPATH or ZXMPPTHUMBPATH, stored relative to a Message folder.
    The file is taken only from the Message folder beside the database (folder is the database's own
    folder: the container's, for a database at its root). Where it is not there, or the stored path
    leads out of that folder ('..'), the cell is blank, so a file of another container, or of another
    database of the same container, is not attached. The observed paths start with Media/; one stored with a
    leading Message/ is read the same way."""
    if not stored:
        return ''
    name = Path(stored).name
    parts = stored.split('/')
    if parts[0] == 'Message':
        parts = parts[1:]
    message = _norm(os.path.join(folder, 'Message'))
    wanted = _norm(os.path.join(folder, 'Message', *parts))
    if not wanted.startswith(message + '/'):
        return ''
    found = media_files.get(wanted)
    return check_in_media(found, name) if found else ''


def _conversation_key(container, chat_jid, chat_session):
    """Conversation Key: the container, then the Chat ID; where the row has no Chat ID, 'chat session'
    and its ZCHATSESSION, or nothing, so rows without a chat stay within their own database."""
    if chat_jid:
        return f'{container}/{chat_jid}'
    return f'{container}/chat session {chat_session}' if chat_session is not None else f'{container}/'


def _container_messages(context, files_found, source_path):
    """(rows, sources) of one ChatStorage.sqlite. CallHistory, ContactsV2 and LID are read from the
    database's own folder, and so are the media files (from the Message folder beside it); the metadata
    plist from its app group container.
    CallHistory, ContactsV2, LID and the plist are each listed as a source only where they supplied a
    value; media files are checked in, not listed."""
    contacts_db = _beside(files_found, source_path, 'ContactsV2.sqlite')
    lid_db = _beside(files_found, source_path, 'LID.sqlite')
    used_contacts = used_lid = False
    calls_db = _beside(files_found, source_path, 'CallHistory.sqlite')
    root = _database_container(context, source_path)
    db_folder = os.path.dirname(str(source_path))
    app_group, app_group_source = _app_group(context, files_found, root)
    # the container folder (unique in an extraction, where two containers could share an app group),
    # then the database's folder within it where that is not the container itself
    below = os.path.dirname(_evidence_path(context, source_path))[len(root):]
    container = os.path.basename(root) + below
    media_files = {_norm(f): f for f in files_found}
    calls = _calls_by_id(calls_db)
    used_calls = False
    data_list = []
    contacts = None

    query = '''
    SELECT
        ZWAMESSAGE.Z_PK,
        ZMESSAGEDATE,
        ZISFROMME,
        ZPARTNERNAME,
        ZFROMJID,
        ZTOJID,
        ZWAMESSAGE.ZMEDIAITEM,
        ZTEXT,
        ZSTARRED,
        ZMESSAGETYPE,
        ZLONGITUDE,
        ZLATITUDE,
        ZMEDIALOCALPATH,
        ZXMPPTHUMBPATH,
        ZMETADATA,
        ZWACHATSESSION.ZCONTACTJID,
        ZWAMESSAGE.ZSTANZAID,
        ZWAMESSAGE.ZCHATSESSION,
        ZWAMESSAGE.ZGROUPEVENTTYPE,
        ZWAMESSAGE.ZMESSAGEINFO,
        ZWAMESSAGE.ZPUSHNAME AS MESSAGEPUSHNAME,
        {member_jid} AS MEMBERJID
    FROM ZWAMESSAGE
    LEFT JOIN ZWAMEDIAITEM ON ZWAMESSAGE.Z_PK = ZWAMEDIAITEM.ZMESSAGE
    LEFT JOIN ZWACHATSESSION ON ZWACHATSESSION.Z_PK = ZWAMESSAGE.ZCHATSESSION
    {member_join}
    '''
    has_members = bool(source_path) and does_table_exist_in_db(source_path, 'ZWAGROUPMEMBER') and \
        does_column_exist_in_db(source_path, 'ZWAMESSAGE', 'ZGROUPMEMBER')
    query = query.format(
        member_jid='ZWAGROUPMEMBER.ZMEMBERJID' if has_members else 'NULL',
        member_join='LEFT JOIN ZWAGROUPMEMBER ON ZWAGROUPMEMBER.Z_PK = ZWAMESSAGE.ZGROUPMEMBER'
        if has_members else '')
    push_names = _push_names(source_path)
    # both from ChatStorage.sqlite's own folder; another container's address book is never read for these columns
    lid = _Lid({'LID.sqlite': lid_db, 'ContactsV2.sqlite': contacts_db})
    reactions = _reactions(source_path) if source_path and \
        does_table_exist_in_db(source_path, 'ZWAMESSAGEINFO') else {}


    # a list, read twice: a reply can quote a message that comes after it
    db_records = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))
    by_stanza = {(row['ZCHATSESSION'], row['ZSTANZAID']): row for row in db_records
                 if row['ZCHATSESSION'] is not None and row['ZSTANZAID']}

    for record in db_records:
        message_date = convert_cocoa_core_data_ts_to_utc(
            record['ZMESSAGEDATE'])

        sender = 'Local User' if record['ZISFROMME'] == 1 else record['ZPARTNERNAME']
        receiver = record['ZPARTNERNAME'] if record['ZISFROMME'] == 1 else 'Local User'

        media_local_path = record['ZMEDIALOCALPATH']
        attach_file = _container_media(media_files, db_folder, media_local_path)
        thumb = _container_media(media_files, db_folder, record['ZXMPPTHUMBPATH'])

        number_forward, from_forward, stanza = _read_metadata_fields(record['ZMETADATA'])
        if from_forward:
            if contacts is None:
                contacts = _forwarder_contacts(contacts_db)
            contact = contacts.get(from_forward)
            if contact:
                fullname, phone = contact
                from_forward = f"{fullname} ({phone}) - ({from_forward})"
                used_contacts = True

        lon = record['ZLONGITUDE'] if record['ZMESSAGETYPE'] == 5 else ''
        lat = record['ZLATITUDE'] if record['ZMESSAGETYPE'] == 5 else ''

        direction = _direction(record['ZISFROMME'], record['ZMESSAGETYPE'])
        scheduled, scheduled_for, written_at = _scheduled(record)
        call_id = record['ZSTANZAID'] if record['ZSTANZAID'] in calls else ''
        used_calls = used_calls or bool(call_id)
        member_jid = record['MEMBERJID']
        push_name = book_name = ''
        if member_jid:
            push_name = push_names.get(member_jid, '')
            if contacts is None:
                contacts = _forwarder_contacts(contacts_db)
            book_name = (contacts.get(member_jid) or ('',))[0] or ''
            used_contacts = used_contacts or bool(book_name)

        quoted = by_stanza.get((record['ZCHATSESSION'], stanza)) if stanza else None
        quoted_sender = quoted_text = ''
        if quoted:
            quoted_sender = 'Local User' if quoted['ZISFROMME'] == 1 else \
                (quoted['MEMBERJID'] or quoted['ZFROMJID'] or '')
            quoted_text = _message_text(quoted['ZTEXT'], quoted['ZMESSAGETYPE'], quoted['ZMETADATA']) \
                or f"[message type {quoted['ZMESSAGETYPE']}]"
        elif stanza:
            quoted_text = f'[no match in this chat: stanza id {stanza}]'

        message_text = _message_text(record['ZTEXT'], record['ZMESSAGETYPE'], record['ZMETADATA'])
        buttons = _template(record['ZMETADATA'])[1] \
            if _is_template(record['ZMESSAGETYPE'], record['ZTEXT']) else ''

        sender_id = member_jid or record['ZFROMJID']
        sender_lid = _resolve_lid(lid, push_names, sender_id)
        chat_lid = _resolve_lid(lid, push_names, record['ZCONTACTJID'])
        used_lid = used_lid or bool(sender_lid[0] or chat_lid[0])
        used_contacts = used_contacts or bool(sender_lid[1] or chat_lid[1])

        data_list.append((
            message_date,
            scheduled_for,
            written_at,
            direction,
            sender_id,
            record['ZPARTNERNAME'],
            message_text,
            attach_file,
            record['ZFROMJID'],
            push_name,
            book_name,
            sender,
            receiver,
            record['ZTOJID'],
            thumb,
            record['ZSTARRED'],
            number_forward,
            from_forward,
            lat,
            lon,
            record['ZCONTACTJID'],
            _stored(record['ZMESSAGETYPE']),
            call_id,
            _call_text(calls[call_id], record['ZISFROMME'] == 1) if call_id else '',
            _system_event(record['ZMESSAGETYPE'], record['ZGROUPEVENTTYPE']),
            media_local_path or '',
            quoted_sender,
            quoted_text,
            reactions.get(record['ZMESSAGEINFO'], ''),
            sender_lid[0],
            sender_lid[1],
            sender_lid[2],
            chat_lid[0],
            chat_lid[1],
            buttons,
            scheduled,
            app_group,
            _conversation_key(container, record['ZCONTACTJID'], record['ZCHATSESSION']),
        ))

    sources = [source_path]
    if used_calls:   # CallHistory.sqlite is a source only where a message took a call from it
        sources.append(calls_db)
    if used_contacts:
        sources.append(contacts_db)
    if used_lid:
        sources.append(lid_db)
    if app_group_source:
        sources.append(app_group_source)
    return data_list, sources


@artifact_processor
def whatsAppMessages(context):
    files_found = [str(f) for f in context.get_files_found()]
    # a file of that name in a container's Message folder (a received document) or without the
    # ZWAMESSAGE table (another app) is not read
    chat_dbs = sorted(f for f in files_found if os.path.basename(f) == 'ChatStorage.sqlite'
                      and not _evidence_path(context, f).startswith(f'{_database_container(context, f)}/Message/')
                      and does_table_exist_in_db(f, 'ZWAMESSAGE'))
    data_headers = (
        ('Timestamp', 'datetime'),
        ('Metadata Field 226 (scheduled time, observed)', 'datetime'),
        ('Push Name Field 1 (written time, observed)', 'datetime'),
        'Direction',
        'Sender ID',
        'Chat Name',
        'Message',
        ('Attachment File', 'media'),
        'From ID',
        'Group Sender Push Name',
        'Group Sender Address Book Name',
        'Local User or Chat Name',
        'Receiver',
        'To ID',
        ('Thumb', 'media'),
        'Starred?',
        'Metadata Field 17 (forward count, observed)',
        'Metadata Field 21 (forwarder, observed)',
        'Latitude',
        'Longitude',
        'Chat ID',
        'Message Type (as stored)',
        'Call ID',
        'Call Result',
        'System Event',
        'Local Path To Media',
        'Quoted Sender',
        'Quoted Message',
        'Reactions',
        ('Sender Phone Number (from LID)', 'phonenumber'),
        'Sender Address Book Name (from LID)',
        'Sender Push Name (from LID)',
        ('Chat Phone Number (from LID)', 'phonenumber'),
        'Chat Address Book Name (from LID)',
        'Template Buttons (built from metadata field 24, observed)',
        'Scheduled (observed)',
        'App Group ID',
        'Conversation Key',
        )

    data_list = []
    sources = []
    for chat_db in chat_dbs:
        rows, used = _container_messages(context, files_found, chat_db)
        data_list.extend(rows)
        sources.extend(source for source in used if source not in sources)
    return data_headers, data_list, '\n'.join(sources)


# A profile picture: <JID user>-<picture id>.<jpg or thumb>
_PROFILE_PHOTO = re.compile(r'(\d+)-(\d+)\.(jpg|thumb)$')
_JID_KINDS = {'s.whatsapp.net': 'Contact', 'lid': 'Contact (LID)', 'g.us': 'Group', 'newsletter': 'Channel',
              'bot': 'Bot', 'broadcast': 'Broadcast list'}


def _profile_jids(chat_db):
    """{file name stem: ZJID} of the ZWAPROFILEPICTUREITEM rows whose ZPATH is under Media/Profile."""
    if not does_table_exist_in_db(chat_db, 'ZWAPROFILEPICTUREITEM'):
        return {}
    query = ("SELECT ZJID, ZPATH FROM ZWAPROFILEPICTUREITEM "
             "WHERE ZJID IS NOT NULL AND ZPATH LIKE 'Media/Profile/%'")
    return {path.rsplit('/', 1)[-1]: jid for jid, path in get_sqlite_db_records(chat_db, query)}


@artifact_processor
def whatsAppProfilePhotos(context):
    containers = {}
    for file_found in context.get_files_found():
        file_found = str(file_found)
        container = _container(context, file_found)
        if container:
            containers.setdefault(container, []).append(file_found)

    data_list = []
    source_paths = []
    for _, files in sorted(containers.items()):
        chat_db = next((f for f in files if os.path.basename(f) == 'ChatStorage.sqlite'), None)
        if not chat_db:   # another app's container
            continue
        recorded, photos = _profile_jids(chat_db), {}
        for path in files:
            if '/Media/Profile/' not in path.replace('\\', '/'):
                continue
            name = os.path.basename(path)
            match = _PROFILE_PHOTO.match(name)
            if name == 'Photo.jpg':
                user, picture, ext = 'Self', '0', 'jpg'
            elif match:
                user, picture, ext = match.groups()
            else:
                continue
            # Highest picture ID first for each user. Prefer a full image to its thumbnail.
            photos.setdefault((user, -int(picture)), []).append((ext != 'jpg', path))

        used_chat_db = False
        for (user, _), found in sorted(photos.items()):
            _, path = min(found)
            jid = recorded.get(Path(path).stem, '')
            kind = 'Unknown'
            if jid:
                used_chat_db = True
                kind = _JID_KINDS.get(jid.rpartition('@')[2], 'Unknown')
            elif user == 'Self':
                kind = 'Local account (inferred)'
            data_list.append((
                jid,
                '' if user == 'Self' else user,
                kind,
                check_in_media(path, name=os.path.basename(path)) or '',
            ))
            source_paths.append(path)
        if used_chat_db:
            source_paths.append(chat_db)

    data_headers = ('JID', 'User ID (file name)', 'Kind', ('Photo', 'media'))
    return data_headers, data_list, '\n'.join(source_paths)
