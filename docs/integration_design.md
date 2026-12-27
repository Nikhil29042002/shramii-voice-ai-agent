# Integration design: existing booking platform

The adapter boundary sits at FastAPI. Replace the demo repository with authenticated platform clients while retaining deterministic scheduling validation and event idempotency.

```mermaid
flowchart LR
  Booking[Existing booking platform] -->|Customer API| Adapter[Platform adapter / FastAPI]
  Booking -->|Technician availability API| Adapter
  Adapter -->|Booking creation API| Booking
  Adapter --> Agents[LangGraph agents]
  Agents --> Schedule[PostgreSQL scheduling ledger]
  Agents --> Events[MongoDB conversation events]
  Booking -->|confirmation, cancellation, reschedule webhooks| Adapter
  Adapter -->|call status and escalation webhooks| Ops[Operations / human team]
  Agents --> Ops
```

## Example requests and events

Booking creation: `POST /v1/bookings` with `{ "external_customer_id":"cust-42", "appliance":"refrigerator", "problem":"not cooling", "date":"2026-12-28", "slot":"morning", "idempotency_key":"repair-42-1" }`.

Customer lookup: `GET /v1/customers/cust-42` returns `{ "id":"cust-42", "name":"Example Customer", "phone":"+91…", "language":"hi" }`.

Availability: `GET /v1/technicians/availability?date=2026-12-28&slot=morning&skill=refrigerator` returns `{ "technicians":[{"id":"tech-3","available":true}] }`.

Webhook event envelope: `{ "event_id":"evt-unique", "type":"appointment.confirmed", "occurred_at":"2026-12-27T09:00:00Z", "booking_id":"bk-42", "customer_id":"cust-42", "slot":"morning" }`.

Supported inbound event types: `appointment.confirmed`, `appointment.cancelled`, `appointment.rescheduled`. Outbound webhook types: `call.status` and `human.escalation`; escalation payload includes priority, reason, visit, transcript reference, and created timestamp.

## Reliability and security

- Authenticate service calls with OAuth2 client credentials or signed HMAC webhook requests. Store secrets in a managed secret store and rotate them.
- Verify webhook signatures and timestamps; reject stale or invalid payloads. Use TLS throughout.
- Require idempotency keys on booking writes and deduplicate webhook `event_id` values. Return the original result for retries.
- Retry transient 429/5xx/timeouts with exponential backoff and jitter. Respect `Retry-After`; cap retries and route exhausted events to a durable dead-letter queue.
- Make platform booking creation the authoritative transaction. Persist a local intent/outbox row first, call platform, then reconcile by external booking ID. Do not report success until confirmation is received.
- Enforce a unique `(technician_id, visit_date, time_slot)` constraint in the scheduling database and perform assignment in a transaction. On conflict, refresh availability and offer alternatives.
- Apply per-customer and per-tenant rate limits; protect list endpoints with pagination and role-based access.
- Log correlation IDs, event IDs, outcomes and latency, with phone numbers and transcripts redacted or encrypted under retention policy.
- On platform outage, queue idempotent operations and show pending status. Route safety concerns and unresolved scheduling to a human queue; do not make unconfirmed bookings.
- Replay dead-letter events after repair, reconcile pending intents with the platform, and alert on age and retry count.

Webhook receiver endpoints should be added in the platform adapter deployment, not exposed unauthenticated. The current project only simulates this flow with mock records.
