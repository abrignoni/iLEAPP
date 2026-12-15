__artifacts_v2__ = {
    "chickFilAOrders": {
        "name": "Chick-fil-A - Orders",
        "description": "Order records held in the Chick-fil-A app's Realm database.",
        "author": "@devaartana, @randiPalguna, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Read from active class_OrderObject rows in Documents/default.realm. "
                 "The calculated subtotal plus tax uses the stored subTotalAmount and "
                 "taxAmount. The result is a sum of those two fields only. "
                 "The status and fulfillment destination describe the app's stored state. "
                 "completeDate and deliveryFee were empty on the tested extraction and are not reported.",
        "paths": ('*/Containers/Data/Application/*/Documents/default.realm',),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "receipt",
        "sample_data": {
            "mvs2021_ios14": "iOS 14.4 | com.engauge.Chick-fil-A | 1 row",
        },
    },
    "chickFilAOrderItems": {
        "name": "Chick-fil-A - Order Items",
        "description": "Items and meal components linked to Chick-fil-A orders.",
        "author": "@devaartana, @randiPalguna, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Follows class_OrderObject.lineItems and class_OrderLineItemObject.mealItems "
                 "using Realm object keys within the active snapshot. Only reachable "
                 "items are reported. Retail price and price adjustment are stored fields. "
                 "Modifiers, when present, are rendered with their stored quantities. "
                 "On the tested extraction every item belonged to one order, so Order Number "
                 "was uniform, and Quantity was 1 on every row.",
        "paths": ('*/Containers/Data/Application/*/Documents/default.realm',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shopping-cart",
        "sample_data": {
            "mvs2021_ios14": "iOS 14.4 | com.engauge.Chick-fil-A | 11 rows",
        },
    },
}

from datetime import datetime, timezone
from decimal import Decimal
from math import isfinite
from pathlib import Path

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.realm_parser import parse_realm_file, realm_table_rows

_ORDER = 'class_OrderObject'
_ITEM = 'class_OrderLineItemObject'
_MODIFIER = 'class_OrderLineItemModifierObject'


def _stores(context):
    for file_found in context.get_files_found():
        path = Path(file_found)
        if path.name != 'default.realm' or not path.is_file():
            continue
        source = context.get_relative_path(str(path))
        try:
            parsed = parse_realm_file(path)
        except Exception as error:  # pylint: disable=broad-exception-caught
            logfunc(f'Chick-fil-A: could not decode {source}: {error}')
            continue
        tables = parsed['active']
        if not tables:
            reason = parsed['reason'] or 'no active classes decoded'
            logfunc(f'Chick-fil-A: could not decode {source}: {reason}')
            continue
        order_fields = tables.get(_ORDER, {}).get('column_names', ())
        item_fields = tables.get(_ITEM, {}).get('column_names', ())
        # iOS data-container paths include a per-install UUID. Require the app's
        # order and item schema before attributing any of the rows to Chick-fil-A.
        if {'cfaUid', 'orderId', 'lineItems', 'submitOrderNumber'}.issubset(order_fields) and (
            {'itemTag', 'itemName', 'mealItems'}.issubset(item_fields)
        ):
            yield source, tables


def _utc(value):
    if not isinstance(value, str) or not value.endswith(' UTC'):
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d %H:%M:%S UTC').replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _subtotal_with_tax(subtotal, tax):
    if not all(type(amount) in (float, int) and isfinite(amount) for amount in (subtotal, tax)):
        return None
    return format(Decimal(str(subtotal)) + Decimal(str(tax)), '.2f')


def _links_to(table, field, target):
    return any(
        name == field and column_type == 'linklist' and link_target == target
        for name, column_type, link_target in zip(
            table['column_names'], table['column_types'], table['column_target_tables']
        )
    )


def _indexed_rows(table):
    return {
        key: row for key, row in zip(table['obj_keys'], realm_table_rows(table))
        if key is not None
    }


def _modifiers_text(modifiers, keys):
    labels = []
    for key in keys or ():
        modifier = modifiers.get(key)
        if modifier and modifier.get('name'):
            quantity = modifier.get('quantity')
            label = modifier['name']
            labels.append(label if quantity is None else f'{label} × {quantity}')
    return ', '.join(labels)


@artifact_processor
def chickFilAOrders(context):
    data_headers = (
        ('Submitted At', 'datetime'), ('Created At', 'datetime'), ('Checked In At', 'datetime'),
        'Order Number', 'Order ID', 'Location Number',
        'Status (as stored)', 'Fulfillment Destination', 'Subtotal', 'Tax',
        'Subtotal + Tax (calculated)',
    )
    rows = []
    sources = []
    for source, tables in _stores(context):
        start = len(rows)
        for order in realm_table_rows(tables[_ORDER]):
            subtotal = order.get('subTotalAmount')
            tax = order.get('taxAmount')
            rows.append((
                _utc(order.get('submitDate')), _utc(order.get('createDate')),
                _utc(order.get('checkInDate')),
                order.get('submitOrderNumber'), order.get('orderId'), order.get('locationNumber'),
                order.get('_status'), order.get('_destination'), subtotal, tax,
                _subtotal_with_tax(subtotal, tax),
            ))
        if len(rows) > start:
            sources.append(source)
    return data_headers, rows, '\n'.join(sources)


@artifact_processor
def chickFilAOrderItems(context):
    data_headers = (
        'Order Number', 'Parent Item', 'Item Tag', 'Item Name', 'Quantity',
        'Retail Price', 'Price Adjustment', 'Modifiers',
    )
    rows = []
    sources = []
    for source, tables in _stores(context):
        orders = tables[_ORDER]
        items = tables[_ITEM]
        if not _links_to(orders, 'lineItems', _ITEM):
            logfunc(f'Chick-fil-A: could not verify the order item link target in {source}')
            continue
        item_by_key = _indexed_rows(items)
        has_meal_links = _links_to(items, 'mealItems', _ITEM)
        modifiers = {}
        if _MODIFIER in tables and _links_to(items, 'modifiers', _MODIFIER):
            modifiers = _indexed_rows(tables[_MODIFIER])

        start = len(rows)
        missing = 0
        for order in realm_table_rows(orders):
            pending = [(key, None) for key in reversed(order.get('lineItems') or ())]
            visited = set()
            while pending:
                edge = pending.pop()
                if edge in visited:
                    continue
                visited.add(edge)
                key, parent_key = edge
                item = item_by_key.get(key)
                if item is None:
                    missing += 1
                    continue
                parent = item_by_key.get(parent_key, {})
                rows.append((
                    order.get('submitOrderNumber'), parent.get('itemName'),
                    item.get('itemTag'), item.get('itemName'), item.get('quantity'),
                    item.get('retailPrice'), item.get('priceAdjustment'),
                    _modifiers_text(modifiers, item.get('modifiers')) if modifiers else '',
                ))
                if has_meal_links:
                    pending.extend((child, key) for child in reversed(item.get('mealItems') or ()))
        if missing:
            logfunc(f'Chick-fil-A: {missing} order item links did not resolve in {source}')
        if len(rows) > start:
            sources.append(source)
    return data_headers, rows, '\n'.join(sources)
