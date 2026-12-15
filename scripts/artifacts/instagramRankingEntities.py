"""Instagram ranking entities artifact for iLEAPP."""

import json
from decimal import Decimal
from pathlib import Path

from scripts.ilapfuncs import artifact_processor, get_plist_file_content


PLIST_NAME = "ig-ranking-data-ig-ranking-entity-ids-to-entities-and-additional-user-info.plist"
RANKING_IDS = ("1", "3", "4", "5", "7", "8")


__artifacts_v2__ = {
    "instagram_ranking_entities": {
        "name": "Instagram Ranking Entities",
        "description": (
            "Extracts Instagram ranking scores and related user information "
            "from the ig-ranking-data plist."
        ),
        "author": "Team 19",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-15",
        "requirements": "",
        "category": "Social Media",
        "notes": (
            "Values are reported as stored in the source plist. Ranking scores "
            "are not interpreted as proof of user behavior or account ownership. "
            "In the tested extraction, Verified was uniform (True) across all 13 rows. "
            "In the tested extraction, Following (raw) was uniform (1) across all 13 rows. "
            "In the tested extraction, Followed By was uniform (False) across all 13 rows. "
            "In the tested extraction, Message Request Eligible was uniform (False) "
            "across all 13 rows. "
            "In the tested extraction, Ranking 1 Score was uniform (0.385) across all 13 rows. "
            "In the tested extraction, Ranking 3 Score was uniform (51.385) across all 13 rows. "
            "In the tested extraction, Ranking 4 Score was uniform (51.385) across all 13 rows. "
            "Ranking 5 Score had no values in the tested extraction because Ranking ID 5's "
            "entityIdsToScores mapping was empty."
        ),
        "paths": (
            "*/Library/Caches/*/ig-ranking-data/"
            "ig-ranking-data-ig-ranking-entity-ids-to-entities-and-additional-user-info.plist",
        ),
        "output_types": "standard",
        "artifact_icon": "brand-instagram",
        "sample_data": {
           "instagram_ranking_case1": "Instagram 409.1.0 | 13 rows",
        },
    }
}


def _find_mapping(data, name):
    """Return a dictionary whose key contains the given name."""
    if not isinstance(data, dict):
        return {}

    for key, value in data.items():
        if name.lower() in str(key).lower() and isinstance(value, dict):
            return value

    return {}


def _normalize_key(key):
    key = str(key).split("*")[-1]

    for prefix in ("NSString", "NSNumber", "BOOL", "NSInteger", "NSUInteger"):
        if key.startswith(prefix):
            key = key[len(prefix):]
            break

    return "".join(char.lower() for char in key if char.isalnum())


def _get_field(data, *names):
    if not isinstance(data, dict):
        return None

    names = {_normalize_key(name) for name in names}
    for key, value in data.items():
        if _normalize_key(key) in names:
            return value

    return None


def _decode_ns_decimal_number(value):
    """Convert an archived NSDecimalNumber value to Decimal."""
    if not isinstance(value, dict):
        return None

    mantissa_bytes = value.get("NS.mantissa")
    if not isinstance(mantissa_bytes, (bytes, bytearray)):
        return None

    if "NS.exponent" not in value:
        return None
    if not mantissa_bytes:
        return Decimal(0)

    try:
        length = int(value.get("NS.length", len(mantissa_bytes) // 2))
        exponent = int(value["NS.exponent"])
        negative = bool(value.get("NS.negative", False))
        byte_order = "little" if int(value.get("NS.mantissa.bo", 1)) == 1 else "big"

        mantissa = int.from_bytes(
            mantissa_bytes[:min(length * 2, len(mantissa_bytes))],
            byteorder=byte_order,
            signed=False,
        )
        if negative:
            mantissa = -mantissa

        return Decimal(mantissa).scaleb(exponent)
    except (TypeError, ValueError, OverflowError):
        return None


def _display(value):
    if value is None:
        return ""

    decimal_value = _decode_ns_decimal_number(value)
    if decimal_value is not None:
        return format(decimal_value, "f")
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, bytes):
        return value.hex()
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)

    return str(value)


def _get_user_ids(entities, additional, scores):
    user_ids = []
    seen = set()

    for mapping in (entities, additional, *scores.values()):
        if not isinstance(mapping, dict):
            continue

        for user_id in mapping:
            user_id = str(user_id)
            if user_id not in seen:
                seen.add(user_id)
                user_ids.append(user_id)

    return user_ids


def _normalize_id_mapping(mapping):
    if not isinstance(mapping, dict):
        return {}
    return {str(key): value for key, value in mapping.items()}


@artifact_processor
def instagram_ranking_entities(context):
    data_headers = (
        "User ID",
        "Username",
        "Full Name",
        "Verified",
        "Profile Picture URL",
        "WA Eligibility",
        "WA Addressable",
        "Following (raw)",
        "Followed By",
        "Message Request Eligible",
        "Ranking 1 Score",
        "Ranking 3 Score",
        "Ranking 4 Score",
        "Ranking 5 Score",
        "Ranking 7 Score",
        "Ranking 8 Score",
    )

    data_list = []
    source_paths = []

    for file_found in context.get_files_found():
        if Path(str(file_found)).name != PLIST_NAME:
            continue

        source_paths.append(str(file_found))
        decoded = get_plist_file_content(file_found)
        if not isinstance(decoded, dict) or not decoded:
            continue

        ranking_data = _find_mapping(decoded, "rankingTypesToScores")
        entities = _normalize_id_mapping(
            _find_mapping(decoded, "entityIdsToEntities")
        )
        additional = _normalize_id_mapping(
            _find_mapping(decoded, "userIdsToAdditionalInfoDict")
        )

        # The scores are stored one level below each Ranking ID.
        scores = {}
        for ranking_id, ranking_info in ranking_data.items():
            entity_scores = _find_mapping(ranking_info, "entityIdsToScores")
            scores[str(ranking_id)] = _normalize_id_mapping(entity_scores)

        user_ids = _get_user_ids(entities, additional, scores)

        for user_id in user_ids:
            entity = entities.get(user_id, {})
            user = _find_mapping(entity, "user")
            extra = additional.get(user_id, {})

            username = _get_field(user, "userName", "username")
            full_name = _get_field(user, "fullName", "full_name")
            verified = _get_field(user, "verified", "isVerified", "is_verified")
            profile_picture = _get_field(
                user, "profilePicUrl", "profile_pic_url", "profilePicURL"
            )

            wa_eligibility = _get_field(
                extra, "wa_eligibility", "waEligibility", "whatsappEligibility"
            )
            wa_addressable = _get_field(
                extra, "wa_addressable", "waAddressable", "whatsappAddressable"
            )

            friendship_status = _get_field(extra, "friendship_status") or {}
            following = _get_field(friendship_status, "following")
            followed_by = _get_field(friendship_status, "followed_by")

            message_request_eligible = _get_field(
                extra,
                "is_armadillo_message_request_eligible",
                "isMessageRequestEligible",
                "messageRequestEligible",
                "message_request_eligible",
            )

            ranking_scores = []
            for ranking_id in RANKING_IDS:
                score = scores.get(ranking_id, {}).get(user_id)
                ranking_scores.append(_display(score))

            row = (
                user_id,
                _display(username),
                _display(full_name),
                _display(verified),
                _display(profile_picture),
                _display(wa_eligibility),
                _display(wa_addressable),
                _display(following),
                _display(followed_by),
                _display(message_request_eligible),
                *ranking_scores,
            )
            data_list.append(row)

    return data_headers, data_list, "\n".join(source_paths)
