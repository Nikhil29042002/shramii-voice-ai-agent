from app.services.scheduling import assign_technician


def decide(store, customer_id: str, visit_id: str | None, details, transcript: str):
    if details.urgency == "high":
        esc = store.escalate(customer_id, visit_id, "Potential safety hazard", transcript, "high")
        return {"action": "human_handoff", "explanation": "Safety signal detected; routine scheduling stopped and high priority human escalation created.", "escalation": esc}
    if details.needs_clarification:
        esc = store.escalate(customer_id, visit_id, "Unclear or incomplete customer information", transcript)
        return {"action": "clarify", "explanation": "Required service details are missing or ambiguous; human review is available.", "escalation": esc}
    if visit_id and details.preferred_time_slot:
        result = assign_technician(visit_id, details.preferred_time_slot)
        if result.get("escalated"):
            esc = store.escalate(customer_id, visit_id, "Scheduling conflict: no compatible technician slot", transcript)
            result["escalation"] = esc
        return {"action": "scheduled", **result}
    return {"action": "collected", "explanation": "Details captured; the existing appointment remains in place."}
