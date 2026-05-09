import json
from datetime import datetime, timedelta, timezone


def create_fulfillment_update(order: dict) -> dict:
    expected_ship_at = datetime.now(timezone.utc) + timedelta(hours=6)
    return {
        "orderId": order["orderId"],
        "status": "READY_FOR_FULFILLMENT",
        "warehouse": "us-east-1-primary",
        "expectedShipAt": expected_ship_at.isoformat(),
    }


def lambda_handler(event, _context=None):
    order = event.get("order", event)
    update = create_fulfillment_update(order)
    return {"statusCode": 200, "body": json.dumps(update)}


if __name__ == "__main__":
    sample_order = {
        "orderId": "ORD-5001",
        "customerId": "CUST-1001",
        "items": [{"sku": "SKU-100", "quantity": 1, "unitPrice": 29.0}],
        "status": "RECEIVED",
    }
    response = lambda_handler(sample_order)
    print(json.dumps(json.loads(response["body"]), indent=2))
