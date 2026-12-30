"""Idempotent fulfillment transition for INSERT records from DynamoDB Streams."""
import os
def lambda_handler(event, _context=None, table=None):
    if table is None:
        import boto3
        table=boto3.resource("dynamodb").Table(os.environ["ORDER_TABLE_NAME"])
    for record in event.get("Records", []):
        if record.get("eventName") != "INSERT":
            continue
        key=record["dynamodb"]["Keys"]["orderId"]["S"]
        try:
            table.update_item(Key={"orderId":key}, UpdateExpression="SET #s = :ready",
                ConditionExpression="#s = :received",
                ExpressionAttributeNames={"#s":"status"},
                ExpressionAttributeValues={":ready":"READY_FOR_FULFILLMENT",":received":"RECEIVED"})
        except Exception as error:
            if getattr(error,"response",{}).get("Error",{}).get("Code") != "ConditionalCheckFailedException":
                raise
    return {"processed":True}
