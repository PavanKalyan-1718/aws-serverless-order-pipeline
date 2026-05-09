# AWS Serverless Order Pipeline

An event-driven backend starter built in an AWS style using Lambda handlers and a SAM template.

## What It Does

- Receives order creation events
- Validates and enriches payloads
- Simulates persistence to DynamoDB
- Produces fulfillment updates for downstream consumers

## Project Structure

- `template.yaml` - AWS SAM infrastructure definition
- `src/handlers/create_order.py` - accepts and validates incoming orders
- `src/handlers/process_order.py` - builds fulfillment events
- `events/order_created.json` - sample event payload

## Run Locally

```bash
python3 src/handlers/create_order.py
python3 src/handlers/process_order.py
```
