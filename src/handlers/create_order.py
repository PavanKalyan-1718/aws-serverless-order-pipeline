import json
from datetime import datetime, timezone
from uuid import uuid4


def build_order_record(payload: dict) -> dict:
    return {
        "orderId": str(uuid4()),
        "customerId": payload["customerId"],
        "items": payload["items"],
        "status": "RECEIVED",
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "totalAmount": round(
            sum(item["quantity"] * item["unitPrice"] for item in payload["items"]), 2
        ),
    }


def lambda_handler(event, _context=None):
    body = event.get("body", event)
    payload = json.loads(body) if isinstance(body, str) else body

    if "customerId" not in payload or "items" not in payload:
      return {"statusCode": 400, "body": json.dumps({"message": "customerId and items are required"})}

    order_record = build_order_record(payload)

    return {
        "statusCode": 201,
        "body": json.dumps(
            {
                "message": "Order accepted",
                "order": order_record,
            }
        ),
    }


if __name__ == "__main__":
    sample_event = {
        "customerId": "CUST-1001",
        "items": [
            {"sku": "SKU-100", "quantity": 2, "unitPrice": 39.99},
            {"sku": "SKU-220", "quantity": 1, "unitPrice": 89.5},
        ],
    }
    response = lambda_handler(sample_event)
    print(json.dumps(json.loads(response["body"]), indent=2))
