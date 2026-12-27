from datetime import date, timedelta
from fastapi import FastAPI, HTTPException, Query
from app.config import settings
from app.database.store import store
from app.database.mongo import mongo_client
from app.schemas.models import AgentRequest, AssignRequest, CallRequest, ResolveRequest, RescheduleRequest
from app.agents.calling_agent import process_call
from app.agents.orchestrator import run_workflow
from app.rag.knowledge_base import retrieve
from app.services.scheduling import assign_technician

app = FastAPI(title=settings.app_name, version="1.0.0", description="Mock-data appliance repair operations with deterministic scheduling and human escalation.")


@app.get("/health")
def health():
    mongo = mongo_client()
    return {"status": "ok", "mode": "demo/mock", "relational_runtime": "in-memory; SQLAlchemy schema and seed script available", "mongo_persistence": "connected" if mongo is not None else "unavailable; event fallback is in-memory"}

@app.get("/customers")
def customers(): return store.snapshot("customers")

@app.get("/technicians")
def technicians(): return store.snapshot("technicians")

@app.get("/visits")
def visits(): return store.snapshot("visits")

@app.get("/schedule/tomorrow")
def tomorrow_schedule():
    tomorrow = str(date.today() + timedelta(days=1))
    result = {}
    for visit in store.visits:
        if visit["visit_date"] == tomorrow:
            result.setdefault(visit["technician_id"], []).append({**visit, "customer": store.customer(visit["customer_id"])})
    return {"date": tomorrow, "by_technician": result}

@app.get("/waiting-list")
def waiting_list(): return store.snapshot("waiting_list")

@app.post("/calls/simulate")
def simulate_call(request: CallRequest):
    try: return process_call(store, request.customer_id, request.keypad_input, request.response_text, request.no_answer)
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/agents/process")
def process_agents(request: AgentRequest):
    try: return run_workflow(store, request.customer_id, request.keypad_input, request.response_text, request.no_answer)
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/appointments/confirm")
def confirm(customer_id: str):
    try: return process_call(store, customer_id, "1")
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/appointments/cancel")
def cancel(customer_id: str):
    try: return process_call(store, customer_id, "2")
    except KeyError as exc: raise HTTPException(404, str(exc))

@app.post("/appointments/reschedule")
def reschedule(request: RescheduleRequest):
    try:
        result = assign_technician(request.visit_id, request.preferred_time_slot)
        if result.get("escalated"): raise HTTPException(409, result["explanation"])
        return result
    except KeyError as exc: raise HTTPException(404, str(exc))
    except ValueError as exc: raise HTTPException(409, str(exc))

@app.post("/appointments/assign")
def assign(request: AssignRequest):
    try: return {"visit": store.book(request.visit_id, request.technician_id, request.time_slot), "explanation": "Booking committed after checking technician slot uniqueness."}
    except KeyError as exc: raise HTTPException(404, str(exc))
    except ValueError as exc: raise HTTPException(409, str(exc))

@app.get("/escalations")
def escalations(status: str | None = Query(None)):
    items = store.snapshot("escalations")
    return [e for e in items if not status or e["status"] == status]

@app.post("/escalations/{escalation_id}/resolve")
def resolve(escalation_id: str, request: ResolveRequest):
    item = next((e for e in store.escalations if e["id"] == escalation_id), None)
    if not item: raise HTTPException(404, "escalation not found")
    item.update(status="resolved", resolution=request.resolution)
    return item

@app.get("/analytics/summary")
def analytics():
    statuses = {}
    for v in store.visits: statuses[v["status"]] = statuses.get(v["status"], 0) + 1
    return {"appointments": len(store.visits), "visit_statuses": statuses, "call_outcomes": {x: sum(c["outcome"] == x for c in store.call_responses) for x in sorted({c["outcome"] for c in store.call_responses})}, "waiting_list": sum(w["status"] == "waiting" for w in store.waiting_list), "pending_escalations": sum(e["status"] == "pending" for e in store.escalations), "technician_workload": {t["id"]: sum(v["technician_id"] == t["id"] and v["status"] != "cancelled" for v in store.visits) for t in store.technicians}, "mode": "demo/mock"}

@app.get("/rag/query")
def rag_query(q: str = Query(min_length=2), customer_id: str | None = None):
    return retrieve(q, customer_id)

@app.get("/events")
def events(): return store.snapshot("events")
