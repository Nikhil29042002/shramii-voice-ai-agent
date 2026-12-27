from app.agents.calling_agent import process_call
from app.agents.detail_agent import extract_details
from app.agents.decision_agent import decide


def run_workflow(store, customer_id: str, keypad_input=None, response_text=None, no_answer=False):
    from app.graph.workflow import workflow
    if workflow is not None:
        state = workflow.invoke({"customer_id": customer_id, "keypad_input": keypad_input or "", "response_text": response_text or "", "no_answer": no_answer})
        call = state.get("call", {})
        details = state.get("details")
        decision = state.get("decision")
        store.events.append({"agent": "orchestrator", "outcome": call.get("outcome"), "customer_id": customer_id, "decision": decision})
        return {"call": call, "details": details, "decision": decision, "workflow": "LangGraph: calling -> conditional detail collection -> deterministic decision"}
    call = process_call(store, customer_id, keypad_input, response_text, no_answer)
    visit = call.get("visit")
    details, decision = None, None
    if call["outcome"] in ("confirmed", "reschedule_requested") and response_text:
        details = extract_details(response_text)
        decision = decide(store, customer_id, visit["id"] if visit else None, details, response_text)
    store.events.append({"agent": "orchestrator", "outcome": call["outcome"], "customer_id": customer_id, "decision": decision})
    return {"call": call, "details": details.model_dump() if details else None, "decision": decision, "workflow": "calling -> detail collection -> deterministic decision -> persistence"}
