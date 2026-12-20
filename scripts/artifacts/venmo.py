__artifacts_v2__ = {
    "venmo_transactions": {
        "name": "Venmo - Transactions",
        "description": "Payment stories (action pay or charge) from the Venmo PrivateFeed, "
                       "PublicFeed and FriendsFeed files. A row is one story record in one feed "
                       "file, and the story need not involve the device's account. For a charge "
                       "the payment's target is shown as Payer and its actor as Receiver. The "
                       "module does not read Status when it assigns them, so Payer does not show "
                       "that money moved. Other stories are skipped.",
        "author": "@jfarley248",
        "creation_date": "2021-09-25",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "A story cached in more than one feed file gives a row for each: on "
                 "hickman_ios14, 12 story ids were in both FriendsFeed and PrivateFeed. Date "
                 "Created is the story's date_created and Date Completed the payment's "
                 "date_completed, ISO 8601 text with a trailing Z, shown in UTC; what event each "
                 "of the two times marks is not established. Payer and "
                 "Receiver are assigned by the module from the payment's actor and target: for "
                 "pay the actor is Payer, for charge the target is Payer. Context is a sentence "
                 "the module builds from those names and the amount (paid or charged); it is not "
                 "a stored value and does not read Status. Amount is blank where the payment "
                 "has no amount; on the tested images that was every PublicFeed row (20 on "
                 "hickman_ios13, 13 on hickman_ios14) and no other row. Transaction Type is the "
                 "story's type key; only stories of type payment are listed, so it holds "
                 "payment on every row.",
        "paths": ('*PrivateFeed','*PublicFeed','*FriendsFeed'),
        "output_types": "standard",
        "artifact_icon": "currency-dollar",
        "sample_data": {
            "hickman_ios13": "iOS 13.3.1 | Venmo 7.47.1 | 30 rows",
            "hickman_ios14": "iOS 14.3 | Venmo 8.14.1 | 39 rows",
        }
    },
    "venmo_users": {
        "name": "Venmo - Users",
        "description": "Users named as actor or target in the stories cached in the Venmo "
                       "PrivateFeed, PublicFeed and FriendsFeed files. One row per user id and "
                       "username. A user listed here need not have transacted with the device's "
                       "account.",
        "author": "@jfarley248",
        "creation_date": "2021-09-25",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Date Joined is the date_joined text of the user record in the feed, read as "
                 "UTC. It is blank where the stored text is on 0001-01-01; what that value "
                 "records is not established. Users are kept apart by id and username, "
                 "because the id alone does not separate them: on hickman_ios14 the 13 "
                 "PublicFeed stories hold one number as story id, payment id and the id of all "
                 "26 user records, which carry 25 different usernames; on those rows User ID is "
                 "that shared number and does not identify the user. Username matches the "
                 "Payer Username and Receiver Username columns of Venmo - Transactions, which "
                 "has no user id column. First Source File is the first feed file, in "
                 "the order the files were read, that held the user; a user can be in more than "
                 "one.",
        "paths": ('*PrivateFeed', '*PublicFeed', '*FriendsFeed'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "hickman_ios13": "iOS 13.3.1 | Venmo 7.47.1 | 42 rows",
            "hickman_ios14": "iOS 14.3 | Venmo 8.14.1 | 27 rows",
        }
    }
}

from scripts.ilapfuncs import (
    artifact_processor,
    logfunc,
    convert_ts_human_to_utc,
    get_plist_file_content
)


def process_user(users, user_data, source_file):
    """Add a Venmo user to the collection, one entry per (id, username)."""
    if not isinstance(user_data, dict):
        return

    user_id = user_data.get('id')
    key = (user_id, user_data.get('username', ''))
    if not user_id or key in users:
        return

    joined_str = user_data.get('date_joined')
    joined = convert_ts_human_to_utc(
        joined_str.replace('T', ' ').replace('Z', '')
    ) if joined_str and not joined_str.startswith('0001-01-01') else ''

    users[key] = (
        joined,
        user_id,
        user_data.get('username', ''),
        user_data.get('display_name', ''),
        user_data.get('first_name', ''),
        user_data.get('last_name', ''),
        user_data.get('friend_status', ''),
        str(user_data.get('is_blocked', '')),
        str(user_data.get('is_active', '')),
        str(user_data.get('is_payable', '')),
        user_data.get('identity_type', ''),
        user_data.get('profile_picture_url', ''),
        source_file,
    )


@artifact_processor
def venmo_transactions(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()

    data_headers = (
        ('Date Created', 'datetime'),
        ('Date Completed', 'datetime'),
        'Action', 'Payer', 'Payer Username',
        'Receiver', 'Receiver Username',
        'Note', 'Amount', 'Status', 'Audience', 'Transaction Type', 'Context',
        'Source File'
    )

    for file_found in files_found:
        file_found = str(file_found)

        plist_data = get_plist_file_content(file_found)

        if not isinstance(plist_data, dict):
            continue

        source_paths.add(file_found)

        for row in plist_data.get('stories', []):
            if not isinstance(row, dict):
                continue

            transaction_type = row.get('type')
            payment = row.get('payment')
            if transaction_type != 'payment' or not isinstance(payment, dict):
                if transaction_type != 'disbursement':
                    logfunc(f'Unsupported Venmo transaction type: {transaction_type}')
                continue

            if payment.get('type') != 'payment':
                logfunc(f"Unsupported Venmo payment type: {payment.get('type')}")
                continue

            action = payment.get('action', '')
            if action not in ('charge', 'pay'):
                logfunc(f'Unsupported Venmo payment action: {action}')
                continue

            t_created_str = row.get('date_created')
            t_created = convert_ts_human_to_utc(t_created_str.replace('T', ' ').replace('Z', '')) if t_created_str else ''

            t_completed_str = payment.get('date_completed')
            t_completed = convert_ts_human_to_utc(t_completed_str.replace('T', ' ').replace('Z', '')) if t_completed_str else ''

            note = payment.get('note', '')
            amount = payment.get('amount', '')
            status = payment.get('status', '')
            audience = row.get('audience', '')

            actor = payment.get('actor', {})
            target = payment.get('target', {})
            target_user = target.get('user', {}) if isinstance(target, dict) else {}
            if not isinstance(actor, dict):
                actor = {}
            if not isinstance(target_user, dict):
                target_user = {}

            payer = ''
            payer_id = ''
            receiver = ''
            receiver_id = ''
            context_str = ''

            if action == 'charge':
                receiver = actor.get('display_name', '')
                receiver_id = actor.get('username', '')
                payer = target_user.get('display_name', '')
                payer_id = target_user.get('username', '')
                context_str = f'{receiver} charged {payer}'
                if amount:
                    context_str += f' {amount}'

            else:
                payer = actor.get('display_name', '')
                payer_id = actor.get('username', '')
                receiver = target_user.get('display_name', '')
                receiver_id = target_user.get('username', '')
                context_str = f'{payer} paid {receiver}'
                if amount:
                    context_str += f' {amount}'

            source_file = context.get_relative_path(file_found)
            data_list.append((
                t_created, t_completed, action, payer, payer_id,
                receiver, receiver_id, note, amount, status,
                audience, transaction_type, context_str, source_file
            ))

    if not data_list:
        logfunc('No Venmo transactions found.')
        return data_headers, [], '\n'.join(sorted(source_paths))

    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def venmo_users(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = set()

    data_headers = (
        ('Date Joined', 'datetime'),
        'User ID', 'Username',
        'Display Name', 'First Name', 'Last Name',
        'Friend Status', 'Is Blocked', 'Is Active', 'Is Payable',
        'Identity Type', 'Profile Pic URL',
        'First Source File'
    )

    users = {}

    for file_found in files_found:
        file_found = str(file_found)

        plist_data = get_plist_file_content(file_found)

        if not isinstance(plist_data, dict):
            continue

        source_paths.add(file_found)

        for row in plist_data.get('stories', []):
            if not isinstance(row, dict):
                continue

            payment = row.get('payment')
            if not isinstance(payment, dict):
                continue

            target = payment.get('target')
            target_user = target.get('user') if isinstance(target, dict) else None
            source_file = context.get_relative_path(file_found)

            process_user(users, payment.get('actor'), source_file)
            process_user(users, target_user, source_file)

    data_list = list(users.values())

    if not data_list:
        logfunc('No Venmo users found.')
        return data_headers, [], '\n'.join(sorted(source_paths))

    return data_headers, data_list, '\n'.join(sorted(source_paths))
