from datetime import datetime, timezone

PROMPT = "Hello! This is the home appliance repair service. You have a repair visit scheduled for tomorrow. Press 1 to confirm your visit, press 2 to cancel, or press 3 to reschedule."


def process_call(store, customer_id: str, keypad_input: str | None = None, response_text: str | None = None, no_answer: bool = False):
    customer = store.customer(customer_id)
    if not customer: raise KeyError("customer not found")
    visit = store.visit_for(customer_id)
    text = (response_text or "").strip()
    lower = text.casefold()
    if customer["do_not_call"] and not ("do not call" in lower or "don't call" in lower or "stop calling" in lower or "phone mat" in lower):
        outcome, message = "suppressed_opt_out", "Automated call suppressed because this customer opted out."
    elif "do not call" in lower or "don't call" in lower or "stop calling" in lower or "phone mat" in lower:
        customer["do_not_call"] = True
        outcome, message = "opted_out", "Your do-not-call preference has been recorded."
    elif no_answer:
        outcome, message = "no_answer", "No answer recorded. Your appointment remains unchanged."
        if visit: visit["call_status"] = "no_answer"
    elif keypad_input not in ("1", "2", "3"):
        outcome, message = "invalid", "Please press 1 to confirm, 2 to cancel, or 3 to reschedule."
    elif keypad_input == "2":
        outcome, message = "cancelled", "Your appointment cancellation has been recorded."
        if visit: visit["status"] = "cancelled"
    elif keypad_input == "3":
        outcome, message = "reschedule_requested", "What time slot would work better: morning, afternoon, or evening?"
        if visit: visit["status"] = "reschedule_requested"
    elif any(x in lower for x in ("not be home", "won't be home", "will not be home", "not home", "ghar par nahi")):
        outcome, message = "reschedule_requested", "I understand. What time slot would work better: morning, afternoon, or evening?"
        if visit: visit["status"] = "reschedule_requested"
    else:
        outcome, message = "confirmed", "Thank you. Your visit is confirmed."
        if visit: visit.update(status="confirmed", call_status="confirmed")
    record = {"id": f"CR{len(store.call_responses)+1:04}", "customer_id": customer_id, "visit_id": visit["id"] if visit else None, "keypad_input": keypad_input, "response_text": text, "outcome": outcome, "message": message, "created_at": datetime.now(timezone.utc).isoformat()}
    if outcome == "cancelled":
        from app.services.scheduling import fill_cancelled_slots
        record["waiting_list_allocations"] = fill_cancelled_slots(store)
    store.call_responses.append(record)
    store.events.append({"agent": "calling", **record})
    try:
        from app.database.mongo import persist_document
        record["mongo_persisted"] = persist_document("call_events", {**record, "transcript": text})
    except Exception:
        record["mongo_persisted"] = False
    return {"prompt": PROMPT, "outcome": outcome, "message": message, "call": record, "visit": visit}
