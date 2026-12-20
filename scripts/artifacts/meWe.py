__artifacts_v2__ = {
    'meWeMessages': {
        'name': 'MeWe - Chats',
        'description': 'Chat messages from the MeWe application, with the attachments linked to '
                       'each message and the mlat and mlon values of a link in the message text',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Social Media',
        'notes': 'Latitude and Longitude are parsed out of a message text that carries mlat= '
                 'followed by mlon=; only the first pair in a text is read. On hc_ios18_7, '
                 'hc_ios26, hickman_ios13, hickman_ios14 and iphone11_ios17 every such text was '
                 'an OpenStreetMap link (20 message rows, 15 distinct message ids; hc_ios18_7 and '
                 'hc_ios26 hold a byte-identical store); '
                 'whether the app writes that link when a user shares a location, and whose '
                 'location it is, is not established. '
                 'Conversation is built by this module from the names of the thread\'s senders '
                 'other than the user flagged ZCURRENTUSER, using the stored ZSENDER value for a '
                 'sender with no ZUSER row (one sender each on hickman_ios13 and hickman_ios14), '
                 'or the thread id when there is no other sender; it is not a title the app '
                 'stored. From Me compares the sender with that flagged user, and is 0 on every '
                 'row when no ZUSER row is flagged (each tested store had one). Edited is '
                 'ZEDITEDDATE read the same way as Timestamp; it was empty on every message of '
                 'the tested stores, so that reading has not been checked. ZCHATATTACHMENT rows '
                 'with no ZCHATMESSAGE value are not reported (3 of 6 on hc_ios18_7, 2 of 6 on '
                 'hickman_ios13).',
        'paths': ('*/mobile/Containers/Data/Application/*/Documents/sgrouplesdb.sqlite*',),
        'output_types': 'all',
        'artifact_icon': 'message',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 53 rows across 4 threads',
        },
        'data_views': {
            'conversation': {
                'conversationDiscriminatorColumn': 'Thread ID',
                'conversationLabelColumn': 'Conversation',
                'textColumn': 'Message',
                'directionColumn': 'From Me',
                'directionSentValue': 1,
                'timeColumn': 'Timestamp',
                'senderColumn': 'Sender',
            }
        }
    },
    'meWeContacts': {
        'name': 'MeWe - Contacts',
        'description': 'MeWe users in the application\'s ZUSER table, with ZCONTACT fields and '
                       'profile flags. Is Contact, Following, Follower and Muted read Yes when any '
                       'ZPROFILE row for the user has the flag set; which party follows which is '
                       'not established',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Social Media',
        'notes': 'A row is any user the ZUSER table holds. On each tested store fewer than half of '
                 'the users had a ZCONTACT row (none of 46 on the store that hc_ios18_7 and '
                 'hc_ios26 both hold, 1 of 5 on hickman_ios13, 2 of 6 on hickman_ios14, 3 of 7 '
                 'on iphone11_ios17), so a row is not by itself evidence of a contact relationship. ZCONTACT Created is '
                 'ZCONTACT.ZCREATEDDATE read as Cocoa seconds in UTC, as for the store\'s other '
                 'TIMESTAMP columns; it was empty on every ZCONTACT row of the tested stores, '
                 'so neither that reading nor what it marks has been checked. A blank flag means '
                 'the stored value was 0 or empty, or that this version of the store has no such '
                 'column: hickman_ios13 and hickman_ios14 have no ZISFOLLOWING, ZISFOLLOWER or '
                 'ZISMUTED column and no Verified, Premium or Public column in ZUSER, and the run '
                 'log lists absent columns. Is Contact and Muted were Yes on no row of the tested '
                 'stores. Followers Count and Following Count are the largest value among the '
                 'user\'s ZPROFILE rows. Current User reads Yes for the user whose ZCURRENTUSER is set.',
        'paths': ('*/mobile/Containers/Data/Application/*/Documents/sgrouplesdb.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'address-book',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 7 rows',
        },
    },
    'meWePosts': {
        'name': 'MeWe - Posts',
        'description': 'Posts in the MeWe application\'s ZPOST table, with the group and page ids '
                       'recorded on each',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Social Media',
        'notes': 'Source is ZSOURCE as stored: combinedFeed, profileFeed and '
                 'aggregatedDiscoverFeed on the tested stores. No post on hc_ios18_7, hc_ios26, '
                 'hickman_ios13, hickman_ios14 and iphone11_ios17 had the user flagged '
                 'ZCURRENTUSER as its author, so a row need not be the account\'s own post.',
        'paths': ('*/mobile/Containers/Data/Application/*/Documents/sgrouplesdb.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'news',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 33 rows',
        },
    },
    'meWeGroups': {
        'name': 'MeWe - Groups',
        'description': "Groups in the MeWe application's ZGROUP table",
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Social Media',
        'notes': 'A row is any group the ZGROUP table holds; it is not by itself evidence that '
                 'the account is a member. Cached Post Count is the number of ZPOST rows with '
                 'that group id, counted by this module. A blank flag means 0, empty, or a '
                 'column this version of the store lacks.',
        'paths': ('*/mobile/Containers/Data/Application/*/Documents/sgrouplesdb.sqlite*',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'users-group',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 1 row',
        },
    },
    'meWePolls': {
        'name': 'MeWe - Polls',
        'description': 'Polls in the MeWe application\'s ZPOLL table, with their options and vote '
                       'counts',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Social Media',
        'notes': 'Options, votes and the option flagged ZISSELECTED are read from ZPOLLOPTION '
                 'through its Z<number>OPTIONS column, which holds the Z_PK of the ZPOLL row. '
                 'The number in that column name differs between stores: Z29OPTIONS on '
                 'iphone11_ios17, hc_ios18_7 and hc_ios26, Z30OPTIONS on hickman_ios13 and '
                 'hickman_ios14, in each case the Z_ENT of the Poll entity in Z_PRIMARYKEY. '
                 'The module reads the name from the table itself. Only iphone11_ios17 holds '
                 'poll rows (10 polls, 48 options, every option resolving to a poll); the other '
                 'four stores hold none, so reading under another column number was exercised '
                 'on a constructed copy only. If no such column is found the option columns '
                 'and Option Count are blank and the log says so. Options Flagged ZISSELECTED '
                 'lists the options whose ZISSELECTED is 1; what that flag records is not '
                 'established, and it was set on no option on iphone11_ios17. Post Created is the '
                 'ZCREATIONDATE of the post that carries the poll. End Date is ZPOLL.ZENDDATE '
                 'read as Cocoa seconds in UTC; it and Closed were empty on all 10 polls, so '
                 'neither has been checked.',
        'paths': ('*/mobile/Containers/Data/Application/*/Documents/sgrouplesdb.sqlite*',),
        'output_types': 'standard',
        'artifact_icon': 'chart-bar',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 10 rows',
        },
    },
    'meWeAccount': {
        'name': 'MeWe - Account Information',
        'description': 'Details of the account in the MeWe ZCURRENTUSER table',
        'author': '@AlexisBrignoni',
        'creation_date': '2026-07-25',
        'last_update_date': '2026-12-20',
        'requirements': 'none',
        'category': 'Social Media',
        'notes': 'ZJAILDATE is ZCURRENTUSER.ZJAILDATE read as Cocoa seconds in UTC, as for the '
                 'store\'s other TIMESTAMP columns. It was '
                 'empty on hc_ios18_7, hc_ios26, hickman_ios13, hickman_ios14 and '
                 'iphone11_ios17, and what it records is not established.',
        'paths': ('*/mobile/Containers/Data/Application/*/Documents/sgrouplesdb.sqlite*',),
        'output_types': ['html', 'tsv', 'lava'],
        'artifact_icon': 'user',
        'sample_data': {
            'iphone11_ios17': 'iOS 17.3 | 1 row',
        },
    },
}

import re

from scripts.ilapfuncs import artifact_processor, \
    get_file_path, get_sqlite_db_records, null_absent_columns, convert_cocoa_core_data_ts_to_utc, \
    logfunc

# Coordinates appear in message text as an OpenStreetMap link,
# e.g. https://www.openstreetmap.org/?mlat=<lat>&mlon=<lon>
OSM_COORDS_RE = re.compile(r'mlat=(-?\d+\.?\d*)&(?:amp;)?mlon=(-?\d+\.?\d*)')

# Resolves a MeWe user ID to the best available display name.
USER_NAME_SQL = '''
    COALESCE(
        u.ZNAME,
        TRIM(COALESCE(u.ZFIRSTNAME, '') || ' ' || COALESCE(u.ZLASTNAME, '')),
        u.ZHANDLE
    )
'''


def _parse_shared_location(text):
    """Return (latitude, longitude) from the first mlat/mlon pair in the message body."""
    if not text:
        return '', ''
    match = OSM_COORDS_RE.search(text)
    if not match:
        return '', ''
    return match.group(1), match.group(2)


def _column_exists(source_path, table, column):
    """Whether a column is present, so the account query survives MeWe schema versions
    that drop version-specific columns such as the DSNP (web3) fields."""
    rows = get_sqlite_db_records(
        source_path,
        f"SELECT 1 FROM pragma_table_info('{table}') WHERE name = '{column}'")
    return any(True for _ in rows)


@artifact_processor
def meWeMessages(context):
    source_path = get_file_path(context.get_files_found(), 'sgrouplesdb.sqlite')
    data_list = []

    query = f'''
    SELECT
        m.ZDATE,
        m.ZEDITEDDATE,
        m.ZTEXT AS message,
        m.ZORIGINALTEXT AS originalText,
        m.ZSENDER AS senderId,
        {USER_NAME_SQL} AS senderName,
        m.ZTHREADID AS threadId,
        m.ZMESSAGEID AS messageId,
        m.ZREPLYMESSAGEID AS replyMessageId,
        m.ZDELETEDBYSENDER AS deletedBySender,
        m.ZDISAPPEARINGTYPE AS disappearingType,
        m.ZEVENTTYPE AS eventType,
        m.ZCALLDURATION AS callDuration,
        m.ZCALLHASVIDEO AS callHasVideo,
        m.ZTZDATESTR AS localTimeString,
        t.ZCHATTYPE AS chatType,
        t.ZSTARTEDBY AS startedBy,
        cur.ZUSERID AS currentUserId,
        (SELECT GROUP_CONCAT(a.ZATYPE, ', ') FROM ZCHATATTACHMENT a
          WHERE a.ZCHATMESSAGE = m.Z_PK) AS attachmentType,
        (SELECT GROUP_CONCAT(a.ZFILENAME, ', ') FROM ZCHATATTACHMENT a
          WHERE a.ZCHATMESSAGE = m.Z_PK AND a.ZFILENAME IS NOT NULL) AS attachmentName,
        (SELECT GROUP_CONCAT(a.ZURL, ', ') FROM ZCHATATTACHMENT a
          WHERE a.ZCHATMESSAGE = m.Z_PK AND a.ZURL IS NOT NULL) AS attachmentUrl,
        (SELECT GROUP_CONCAT(DISTINCT other.ZUSERID) FROM ZCHATMESSAGE om
           JOIN ZUSER other ON other.ZUSERID = om.ZSENDER
          WHERE om.ZTHREADID = m.ZTHREADID) AS threadParticipantIds
    FROM ZCHATMESSAGE m
    LEFT JOIN ZUSER u ON u.ZUSERID = m.ZSENDER
    LEFT JOIN ZCHATTHREAD t ON t.ZTHREADID = m.ZTHREADID
    LEFT JOIN ZUSER cur ON cur.ZCURRENTUSER = 1
    ORDER BY m.ZDATE
    '''

    # Name each thread after its participants other than the account holder, so
    # a one-to-one chat reads as the other person's name.
    thread_labels = {}
    records = list(get_sqlite_db_records(source_path, null_absent_columns(source_path, query)))
    for record in records:
        thread_id = record['threadId']
        if thread_id in thread_labels:
            continue
        others = [name for name in _thread_other_names(records, thread_id,
                                                       record['currentUserId'])]
        thread_labels[thread_id] = ', '.join(others) if others else thread_id

    for record in records:
        latitude, longitude = _parse_shared_location(record['message'])
        current_user_id = record['currentUserId']
        from_me = 1 if current_user_id and record['senderId'] == current_user_id else 0

        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZDATE']),
            convert_cocoa_core_data_ts_to_utc(record['ZEDITEDDATE']) if record['ZEDITEDDATE'] else '',
            from_me,
            record['senderName'],
            thread_labels.get(record['threadId'], record['threadId']),
            record['message'],
            record['threadId'],
            record['chatType'],
            record['senderId'],
            latitude,
            longitude,
            record['attachmentType'],
            record['attachmentName'],
            record['attachmentUrl'],
            record['originalText'],
            'Yes' if record['deletedBySender'] else '',
            record['disappearingType'],
            record['eventType'],
            record['callDuration'] or '',
            'Yes' if record['callHasVideo'] else '',
            record['messageId'],
            record['replyMessageId'],
        ))

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Edited', 'datetime'),
        'From Me',
        'Sender',
        'Conversation',
        'Message',
        'Thread ID',
        'Chat Type',
        'Sender ID',
        'Latitude',
        'Longitude',
        'Attachment Type',
        'Attachment Name',
        'Attachment URL',
        'Original Text',
        'Deleted By Sender',
        'Disappearing Type',
        'Event Type',
        'Call Duration',
        'Call Has Video',
        'Message ID',
        'Reply To Message ID',
    )

    return data_headers, data_list, source_path


def _thread_other_names(records, thread_id, current_user_id):
    """Distinct sender names in a thread, excluding the account holder."""
    seen = {}
    for record in records:
        if record['threadId'] != thread_id:
            continue
        if current_user_id and record['senderId'] == current_user_id:
            continue
        name = record['senderName'] or record['senderId']
        if name:
            seen[name] = None
    return list(seen)


@artifact_processor
def meWeContacts(context):
    source_path = get_file_path(context.get_files_found(), 'sgrouplesdb.sqlite')
    data_list = []

    query = f'''
    SELECT
        {USER_NAME_SQL} AS name,
        u.ZHANDLE AS handle,
        u.ZUSERID AS userId,
        u.ZFIRSTNAME AS firstName,
        u.ZLASTNAME AS lastName,
        u.ZISVERIFIED AS verified,
        u.ZISPREMIUM AS premium,
        u.ZISPUBLIC AS public,
        u.ZCURRENTUSER AS isCurrentUser,
        u.ZDSNPHANDLE AS dsnpHandle,
        c.ZCONTACTID AS contactId,
        c.ZCONTACTTYPE AS contactType,
        c.ZINVITATIONTYPE AS invitationType,
        c.ZCREATEDDATE AS contactCreated,
        p.followersCount,
        p.followingCount,
        p.isContact,
        p.isFollowing,
        p.isFollower,
        p.isMuted
    FROM ZUSER u
    LEFT JOIN ZCONTACT c ON c.ZUSER = u.Z_PK
    -- MeWe keeps several ZPROFILE rows per user (one per context the profile was
    -- loaded in), so collapse them to a single row before joining.
    LEFT JOIN (
        SELECT
            ZUSER,
            MAX(ZFOLLOWERSCOUNT) AS followersCount,
            MAX(ZFOLLOWINGCOUNT) AS followingCount,
            MAX(ZISCONTACT) AS isContact,
            MAX(ZISFOLLOWING) AS isFollowing,
            MAX(ZISFOLLOWER) AS isFollower,
            MAX(ZISMUTED) AS isMuted
        FROM ZPROFILE
        GROUP BY ZUSER
    ) p ON p.ZUSER = u.Z_PK
    ORDER BY name
    '''

    for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['contactCreated']) if record['contactCreated'] else '',
            record['name'],
            record['handle'],
            record['userId'],
            record['firstName'],
            record['lastName'],
            'Yes' if record['isCurrentUser'] else '',
            record['contactType'],
            record['invitationType'],
            'Yes' if record['isContact'] else '',
            'Yes' if record['isFollowing'] else '',
            'Yes' if record['isFollower'] else '',
            'Yes' if record['isMuted'] else '',
            'Yes' if record['verified'] else '',
            'Yes' if record['premium'] else '',
            'Yes' if record['public'] else '',
            record['followersCount'],
            record['followingCount'],
            record['dsnpHandle'],
        ))

    data_headers = (
        ('ZCONTACT Created', 'datetime'), 'Name', 'Handle', 'User ID',
        'First Name', 'Last Name', 'Current User', 'Contact Type',
        'Invitation Type', 'Is Contact', 'Following', 'Follower', 'Muted',
        'Verified', 'Premium', 'Public', 'Followers Count', 'Following Count',
        'DSNP Handle')

    return data_headers, data_list, source_path


@artifact_processor
def meWePosts(context):
    source_path = get_file_path(context.get_files_found(), 'sgrouplesdb.sqlite')
    data_list = []

    query = f'''
    SELECT
        p.ZCREATIONDATE,
        p.ZEDITEDDATE,
        p.ZUPDATEDDATE,
        p.ZTEXT AS text,
        p.ZPOSTID AS postId,
        p.ZUSERID AS userId,
        {USER_NAME_SQL} AS authorName,
        p.ZGROUPID AS groupId,
        g.ZNAME AS groupName,
        p.ZPAGEID AS pageId,
        p.ZALBUMNAME AS albumName,
        p.ZCOMMENTSCOUNT AS commentsCount,
        p.ZPHOTOSCOUNT AS photosCount,
        p.ZSHARESCOUNT AS sharesCount,
        p.ZISPUBLIC AS isPublic,
        p.ZISEVERYONE AS isEveryone,
        p.ZISFEATURED AS isFeatured,
        p.ZSOURCE AS source,
        p.ZPARENTPOSTID AS parentPostId,
        p.ZTHREADID AS threadId
    FROM ZPOST p
    LEFT JOIN ZUSER u ON u.ZUSERID = p.ZUSERID
    LEFT JOIN ZGROUP g ON g.ZGROUPID = p.ZGROUPID
    ORDER BY p.ZCREATIONDATE
    '''

    for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['ZCREATIONDATE']) if record['ZCREATIONDATE'] else '',
            convert_cocoa_core_data_ts_to_utc(record['ZEDITEDDATE']) if record['ZEDITEDDATE'] else '',
            record['authorName'],
            record['userId'],
            record['text'],
            record['groupName'],
            record['groupId'],
            record['pageId'],
            record['albumName'],
            record['commentsCount'],
            record['photosCount'],
            record['sharesCount'],
            'Yes' if record['isPublic'] else '',
            'Yes' if record['isEveryone'] else '',
            'Yes' if record['isFeatured'] else '',
            record['source'],
            record['postId'],
            record['parentPostId'],
        ))

    data_headers = (
        ('Created', 'datetime'), ('Edited', 'datetime'), 'Author', 'Author User ID',
        'Text', 'Group Name', 'Group ID', 'Page ID', 'Album Name',
        'Comments Count', 'Photos Count', 'Shares Count', 'Public', 'Everyone',
        'Featured', 'Source', 'Post ID', 'Parent Post ID')

    return data_headers, data_list, source_path


@artifact_processor
def meWeGroups(context):
    source_path = get_file_path(context.get_files_found(), 'sgrouplesdb.sqlite')
    data_list = []

    query = '''
    SELECT
        g.ZNAME AS name,
        g.ZGROUPID AS groupId,
        g.ZDESCRIPTIONPLAIN AS description,
        g.ZOWNERID AS ownerId,
        g.ZROLE AS role,
        g.ZPUBLICROLE AS publicRole,
        g.ZCATEGORY AS category,
        g.ZMEMBERSCOUNT AS membersCount,
        g.ZISPUBLIC AS isPublic,
        g.ZISCONFIRMED AS isConfirmed,
        g.ZISMUTED AS isMuted,
        g.ZISOWNERORADMIN AS isOwnerOrAdmin,
        g.ZEMAIL AS email,
        g.ZPUBLICURLID AS publicUrlId,
        g.ZCHATMODE AS chatMode,
        g.ZUNSEENPOSTSCOUNT AS unseenPostsCount,
        (SELECT COUNT(*) FROM ZPOST p WHERE p.ZGROUPID = g.ZGROUPID) AS postCount
    FROM ZGROUP g
    ORDER BY g.ZNAME
    '''

    for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
        data_list.append((
            record['name'],
            record['groupId'],
            record['description'],
            record['category'],
            record['ownerId'],
            record['role'],
            record['publicRole'],
            record['membersCount'],
            record['postCount'],
            record['unseenPostsCount'],
            'Yes' if record['isPublic'] else '',
            'Yes' if record['isConfirmed'] else '',
            'Yes' if record['isMuted'] else '',
            'Yes' if record['isOwnerOrAdmin'] else '',
            record['chatMode'],
            record['email'],
            record['publicUrlId'],
        ))

    data_headers = (
        'Group Name', 'Group ID', 'Description', 'Category', 'Owner ID', 'Role',
        'Public Role', 'Members Count', 'Cached Post Count', 'Unseen Posts',
        'Public', 'Confirmed', 'Muted', 'Owner Or Admin', 'Chat Mode', 'Email',
        'Public URL ID')

    return data_headers, data_list, source_path


@artifact_processor
def meWePolls(context):
    source_path = get_file_path(context.get_files_found(), 'sgrouplesdb.sqlite')
    data_list = []

    # Core Data names the option-to-poll column after the Poll entity's number
    # (Z29OPTIONS, Z30OPTIONS, ...), which differs between app data models, so the
    # name is read from the table rather than fixed.
    options_fk = ''
    for column in get_sqlite_db_records(
            source_path, "SELECT name FROM pragma_table_info('ZPOLLOPTION')"):
        if re.fullmatch(r'Z\d+OPTIONS', column['name']):
            options_fk = column['name']
            break
    if not options_fk:
        logfunc('MeWe - Polls: no Z<number>OPTIONS column in ZPOLLOPTION; '
                'poll options are not reported')
        options_fk = 'NULL'
        option_count = 'NULL'
    else:
        options_fk = 'o.' + options_fk
        option_count = f'(SELECT COUNT(*) FROM ZPOLLOPTION o WHERE {options_fk} = p.Z_PK)'

    query = f'''
    SELECT
        p.Z_PK AS pollRowId,
        p.ZQUESTION AS question,
        p.ZISCLOSED AS isClosed,
        p.ZENDDATE AS endDate,
        (SELECT GROUP_CONCAT(o.ZTEXT, ' | ') FROM ZPOLLOPTION o
          WHERE {options_fk} = p.Z_PK) AS options,
        (SELECT GROUP_CONCAT(o.ZVOTES, ' | ') FROM ZPOLLOPTION o
          WHERE {options_fk} = p.Z_PK) AS optionVotes,
        {option_count} AS optionCount,
        (SELECT GROUP_CONCAT(o.ZTEXT, ' | ') FROM ZPOLLOPTION o
          WHERE {options_fk} = p.Z_PK AND o.ZISSELECTED = 1) AS selectedOptions,
        (SELECT post.ZPOSTID FROM ZPOST post WHERE post.ZPOLL = p.Z_PK) AS postId,
        (SELECT post.ZUSERID FROM ZPOST post WHERE post.ZPOLL = p.Z_PK) AS postUserId,
        (SELECT post.ZCREATIONDATE FROM ZPOST post WHERE post.ZPOLL = p.Z_PK) AS postCreated
    FROM ZPOLL p
    ORDER BY p.Z_PK
    '''

    for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
        data_list.append((
            convert_cocoa_core_data_ts_to_utc(record['postCreated']) if record['postCreated'] else '',
            convert_cocoa_core_data_ts_to_utc(record['endDate']) if record['endDate'] else '',
            record['question'],
            record['options'],
            record['optionVotes'],
            record['selectedOptions'],
            record['optionCount'],
            'Yes' if record['isClosed'] else '',
            record['postUserId'],
            record['postId'],
        ))

    data_headers = (
        ('Post Created', 'datetime'), ('End Date', 'datetime'), 'Question',
        'Options', 'Option Votes', 'Options Flagged ZISSELECTED', 'Option Count', 'Closed',
        'Posted By User ID', 'Post ID')

    return data_headers, data_list, source_path


@artifact_processor
def meWeAccount(context):
    source_path = get_file_path(context.get_files_found(), 'sgrouplesdb.sqlite')
    data_list = []

    # The DSNP (web3) columns are not present in every MeWe version, so they are
    # selected only when the schema still carries them.
    dsnp_registered = ('cu.ZISDSNPREGISTERED'
                       if _column_exists(source_path, 'ZCURRENTUSER', 'ZISDSNPREGISTERED')
                       else 'NULL')
    dsnp_handle = ('u.ZDSNPHANDLE'
                   if _column_exists(source_path, 'ZUSER', 'ZDSNPHANDLE') else 'NULL')

    query = f'''
    SELECT
        {USER_NAME_SQL} AS name,
        u.ZHANDLE AS handle,
        u.ZUSERID AS userId,
        u.ZFIRSTNAME AS firstName,
        u.ZLASTNAME AS lastName,
        u.ZFINGERPRINT AS fingerprint,
        {dsnp_handle} AS dsnpHandle,
        cu.ZPRIMARYEMAIL AS primaryEmail,
        cu.ZPRIMARYPHONE AS primaryPhone,
        cu.ZCONTACTINVITEID AS contactInviteId,
        cu.ZREGISTERED AS registered,
        {dsnp_registered} AS dsnpRegistered,
        cu.ZJAILSENTENCE AS jailSentence,
        cu.ZJAILDATE AS jailDate
    FROM ZCURRENTUSER cu
    LEFT JOIN ZUSER u ON u.Z_PK = cu.ZUSER
    '''

    for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
        data_list.append((
            record['name'],
            record['handle'],
            record['userId'],
            record['firstName'],
            record['lastName'],
            record['primaryEmail'],
            record['primaryPhone'],
            record['contactInviteId'],
            record['registered'],
            'Yes' if record['dsnpRegistered'] else '',
            record['dsnpHandle'],
            record['fingerprint'],
            convert_cocoa_core_data_ts_to_utc(record['jailDate']) if record['jailDate'] else '',
        ))

    data_headers = (
        'Name', 'Handle', 'User ID', 'First Name', 'Last Name', 'Primary Email',
        ('Primary Phone', 'phonenumber'), 'Contact Invite ID', 'Registered',
        'DSNP Registered', 'DSNP Handle', 'Fingerprint', ('ZJAILDATE', 'datetime'))

    return data_headers, data_list, source_path
