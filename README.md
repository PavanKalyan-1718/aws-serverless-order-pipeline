# AWS Serverless Order Pipeline

[![Handler tests](https://github.com/PavanKalyan-1718/aws-serverless-order-pipeline/actions/workflows/test.yml/badge.svg)](https://github.com/PavanKalyan-1718/aws-serverless-order-pipeline/actions)

Validated order intake with server-owned integer-cent prices, conditional DynamoDB storage, and an idempotent fulfillment transition driven by DynamoDB Streams.

```mermaid
flowchart LR
  API[POST /orders] --> V[Validate and server-price]
  V -->|invalid| Bad[400]
  V --> D[(Conditional DynamoDB put)]
  D -->|retry same payload| Same[200 existing order]
  D -->|key conflict| Conflict[409]
  D --> Stream[DynamoDB INSERT stream]
  Stream --> Worker[Conditional status transition]
  Worker -->|bounded retries exhausted| DLQ[SQS failure destination]
```

## Test
`python3 -m unittest discover -s tests -v`

Request body: `{"customerId":"demo","idempotencyKey":"request-1","items":[{"sku":"SKU-100","quantity":2}]}`. Catalog is a server-owned example; client unitPrice is ignored. Authentication is not configured; do not expose publicly without it. An idempotency key is scoped by customer ID; production must derive that customer from verified identity, not the request body.

## Deployment review
Use AWS SAM build/validate and guided deployment in an authorized sandbox. Deployment incurs AWS costs and has NOT been executed here. Template creates a table stream, function policies, bounded retries and an SQS failure destination. Inspect stream failure metadata and source retention before recovery. Consumer ignores MODIFY events to prevent feedback loops and conditionally changes RECEIVED to READY_FOR_FULFILLMENT. Operational failure behavior still needs live AWS tests.

## Decisions
- Integer cents and a server-owned catalog prevent caller-controlled price calculations.
- Conditional puts give durable retry identity; same key/different normalized payload is a conflict.
- Streams avoid the table-write/queue-send dual-write gap. At-least-once delivery requires a conditional consumer transition.

## Limitations
Tests use an in-memory table double, not live AWS. No auth, real catalog service, inventory reservation, payment provider, live deployment evidence, load measurements or claim of production readiness.
