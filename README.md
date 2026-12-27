# SHRAMII | VOICE AI OPERATIONS

Mock-data appliance repair scheduling with a text call simulator, deterministic multi-agent workflow, safety handoff, REST API and Streamlit operations dashboard.

> **Demo / mock mode:** no phone calls are placed. Data is synthetic. The default repository runs in memory so the demo works without PostgreSQL, MongoDB, or model credentials. It does not claim that memory writes were persisted to external databases.

## What it does

- Simulates confirm, cancel, reschedule, invalid key, no answer and do-not-call outcomes.
- Extracts appliance issue, landmark, preferred slot and language from English/Hinglish/Hindi text. It does not fabricate missing values and flags ambiguous details.
- Uses deterministic skill-aware assignment and conflict prevention. Urgent safety reports, unclear requests, unsupported questions and unavailable schedule decisions can create human escalations.
- Includes ten visits for tomorrow, three technicians and four waiting-list entries.
- Offers a bundled FAQ and mock inspection price list. Unsupported RAG questions explicitly say information is unavailable and create an escalation.
- Provides a LangGraph workflow when installed, SQLAlchemy relational schema, optional MongoDB connector, optional FAISS/Hugging Face ingestion, and a backend-connected dashboard.

## Architecture

Calling → conditional detail collection → deterministic decision/scheduling → PostgreSQL schema and event store; RAG retrieves service documents; escalations are reviewed in Streamlit. See [architecture](docs/architecture.md), [workflow](docs/workflow.md), and [integration design](docs/integration_design.md).

PostgreSQL is appropriate for customers, technicians, visits and booking constraints because those records have relationships and need transactions/unique constraints. MongoDB is appropriate for variable-shaped transcripts, extraction payloads, agent traces and handoff events. The demo currently keeps event records in memory and reports MongoDB status; use the configured Mongo connector for reachable MongoDB. SQLAlchemy models are available, but the runtime demo routes currently use the in-memory mock repository.

## Requirements and install

Python 3.11+ is recommended. Create and activate a virtual environment.

**Windows PowerShell**

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

**Linux/macOS**

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
```

The optional sentence-transformer/FAISS dependencies may download a model at first use. Core demo retrieval does not require those downloads. Set `GEMINI_API_KEY` or `GROQ_API_KEY` only if adding a live language-model provider; deterministic demo logic needs neither. No external model is invoked by default.

## Run

Start the API from the repository root:

```powershell
uvicorn app.main:app --reload
```

```bash
uvicorn app.main:app --reload
```

Start the dashboard in another terminal:

```powershell
streamlit run dashboard/app.py
```

```bash
streamlit run dashboard/app.py
```

API docs: `http://localhost:8000/docs`; dashboard: `http://localhost:8501`. Dashboard backend URL can be changed with `SHRAMII_API_URL`.

## Database setup

Default API state is in-memory, deterministic demo data. SQLAlchemy schema and seed records can be initialized with `python scripts/seed_database.py`; use `DATABASE_URL` from `.env` to target a configured SQL database. The SQL schedule constraint prevents duplicate technician/date/slot bookings, while the live demo scheduler also guards bookings in memory. API scheduling reads and writes currently use the in-memory demo repository, so SQL seed rows are not yet the live API source of truth. MongoDB event writes are attempted only when configured and reachable; response records expose whether persistence succeeded. Docker Compose provisions PostgreSQL and MongoDB alongside API/dashboard. It requires Docker; `.env` is optional for mock mode.

Tomorrow's PostgreSQL schedule by technician:

```sql
SELECT t.id AS technician_id, t.name AS technician, v.visit_date, v.time_slot,
       c.id AS customer_id, c.name AS customer, v.appliance_type, v.status
FROM visits v
JOIN technicians t ON t.id = v.technician_id
JOIN customers c ON c.id = v.customer_id
WHERE v.visit_date = CURRENT_DATE + INTERVAL '1 day'
ORDER BY t.name, v.time_slot;
```

Mongo collection names are `call_events`, `extractions`, `agent_decisions`, `agent_logs`, and `escalations`; ensure collections on first write and index event/customer IDs plus escalation status/priority. Example query: `db.escalations.find({status: "pending"})`. Demo fallback is explicitly in-memory rather than pretending Mongo persisted data.

## REST endpoints

`GET /health`, `/customers`, `/technicians`, `/visits`, `/schedule/tomorrow`, `/waiting-list`, `/escalations`, `/analytics/summary`, `/events`; `POST /calls/simulate`, `/agents/process`, `/appointments/confirm`, `/appointments/cancel`, `/appointments/reschedule`, `/appointments/assign`, `/escalations/{id}/resolve`; `GET /rag/query?q=...`. OpenAPI docs are at `/docs`.

## RAG and observability

Sources: `data/faq.md` and `data/price_list.md`. Current demo retriever performs transparent local keyword matching against those documents. `app/rag/ingestion.py` builds a FAISS index with Hugging Face embeddings when optional dependencies and model access are available. Retrieval source filenames are returned. Unsupported queries create a human escalation.

LangSmith environment settings: `LANGCHAIN_TRACING_V2=true`, `LANGCHAIN_API_KEY=...`, and `LANGCHAIN_PROJECT=shramii-voice-ai-agent`. The workflow and agent calls can be traced when LangChain/LangGraph is installed and configured. Confirm an actual successful trace in the LangSmith project run list; to demonstrate a failure, submit an invalid customer ID and inspect the failed run. This repository does not claim a trace was uploaded without credentials and observed verification. Gemini is selected first when `GEMINI_API_KEY` is set; Groq is the optional alternative. The current detail extractor remains deterministic in the demo path.

## Tests and scenarios

```powershell
pytest -q
python scripts/validate_jsonl.py
python scripts/run_demo.py
```

```bash
pytest -q
python scripts/validate_jsonl.py
python scripts/run_demo.py
```

Eight required cases are covered in `tests/test_mandatory_cases.py`. `data/training_examples.jsonl` contains exactly ten bilingual examples. The examples are demonstration data, not model training.

## Screenshots

Add screenshots here after launching the dashboard: Executive Overview, Call Simulation, Technician Scheduling, and Human Escalations.

## Limitations and future work

- Text simulation only; no telephony or speech-to-text integration.
- English/Hindi extraction is deterministic phrase matching, not a general translation model.
- Dashboard demo data is process-local and resets on restart. The supplied relational schema and Mongo connector need wiring into deployment repositories for durable writes.
- RAG uses keyword demo retrieval unless optional FAISS embedding setup is explicitly called.
- Add authenticated production platform adapters, webhook signature verification, durable queues, retention controls and concurrency/integration tests before production use.
