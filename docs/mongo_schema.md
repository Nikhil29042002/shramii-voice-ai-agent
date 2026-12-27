# MongoDB event documents

When `MONGO_URI` is configured and reachable, call transcripts and escalation records are upserted by stable `id` in `call_events` and `escalations`. A false `mongo_persisted` marker means the event remains in process memory only.

Example call event:

```json
{"id":"CR0001","customer_id":"C001","visit_id":"V001","keypad_input":"1","transcript":"The refrigerator is not cooling","outcome":"confirmed","created_at":"2026-12-27T09:00:00Z"}
```

Example escalation:

```json
{"id":"esc-demo-1","customer_id":"C001","visit_id":"V001","reason":"Potential safety hazard","transcript":"There is a burning smell","priority":"high","status":"pending","created_at":"2026-12-27T09:00:00Z"}
```

Indexes are created on call customer/time and escalation status/priority. Find pending human cases with `db.escalations.find({status: "pending"})`. Documents are upserted by `id`, making event retries idempotent.
