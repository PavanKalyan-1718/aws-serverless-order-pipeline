"""Validated order intake with server-owned prices and conditional persistence."""
import hashlib
import json
import os
from datetime import datetime, timezone

CATALOG = {"SKU-100": 3999, "SKU-220": 8950}

def build_order_record(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object")
    customer = payload.get("customerId")
    key = payload.get("idempotencyKey")
    if not isinstance(customer, str) or not customer.strip() or not isinstance(key, str) or not key.strip():
        raise ValueError("customerId and idempotencyKey are required")
    items = payload.get("items")
    if not isinstance(items, list) or not items or len(items) > 100:
        raise ValueError("items must contain 1 to 100 entries")
    total = 0
    normalized = []
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Invalid item")
        sku, qty = item.get("sku"), item.get("quantity")
        if not isinstance(sku, str) or sku not in CATALOG or type(qty) is not int or not 1 <= qty <= 1000:
            raise ValueError("Invalid SKU or quantity")
        total += CATALOG[sku] * qty
        normalized.append({"sku": sku, "quantity": qty, "unitPriceCents": CATALOG[sku]})
    fingerprint = hashlib.sha256(json.dumps({"customer": customer, "items": normalized}, sort_keys=True).encode()).hexdigest()
    order_id = hashlib.sha256((customer + ":" + key).encode()).hexdigest()
    return {"orderId": order_id, "customerId": customer, "items": normalized,
            "requestHash": fingerprint, "status": "RECEIVED",
            "createdAt": datetime.now(timezone.utc).isoformat(), "totalCents": total}

def lambda_handler(event, _context=None, table=None):
    try:
        body = event.get("body", event)
        payload = json.loads(body) if isinstance(body, str) else body
        record = build_order_record(payload)
    except (ValueError, TypeError, AttributeError):
        return {"statusCode": 400, "body": json.dumps({"message": "Invalid order payload"})}
    if table is None:
        import boto3
        table = boto3.resource("dynamodb").Table(os.environ["ORDER_TABLE_NAME"])
    try:
        table.put_item(Item=record, ConditionExpression="attribute_not_exists(orderId)")
    except Exception as error:
        if getattr(error, "response", {}).get("Error", {}).get("Code") != "ConditionalCheckFailedException":
            raise
        existing = table.get_item(Key={"orderId": record["orderId"]}, ConsistentRead=True).get("Item")
        if not existing or existing.get("requestHash") != record["requestHash"]:
            return {"statusCode": 409, "body": json.dumps({"message": "Idempotency conflict"})}
        return {"statusCode": 200, "body": json.dumps({"order": existing}, default=int)}
    return {"statusCode": 201, "body": json.dumps({"order": record})}
