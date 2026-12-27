from app.database.store import store


def assign_technician(visit_id: str, preferred_time_slot: str | None = None):
    visit = next((v for v in store.visits if v["id"] == visit_id), None)
    if not visit: raise KeyError("visit not found")
    all_slots = ["morning", "afternoon", "evening", "late"]
    choices = ([preferred_time_slot] + [slot for slot in all_slots if slot != preferred_time_slot]) if preferred_time_slot else [visit["time_slot"], *all_slots]
    for slot in dict.fromkeys(choices):
        for technician in store.technicians:
            if visit["appliance_type"] not in technician["skills"]: continue
            try:
                booked = store.book(visit_id, technician["id"], slot)
                return {"visit": booked, "explanation": f"Assigned {technician['name']} to the {slot} slot; skill match and availability verified."}
            except ValueError: continue
    return {"visit": visit, "explanation": "No matching technician slot is available; escalated for manual scheduling.", "escalated": True}


def fill_cancelled_slots(store_instance=store):
    allocations = []
    for visit in [v for v in store_instance.visits if v["status"] == "cancelled"]:
        waiting = next((w for w in store_instance.waiting_list if w["status"] == "waiting" and w["appliance_type"] == visit["appliance_type"]), None)
        if not waiting: continue
        try:
            store_instance.book(visit["id"], visit["technician_id"], visit["time_slot"])
            visit.update(customer_id=waiting["customer_id"], status="scheduled")
            waiting["status"] = "scheduled"
            allocations.append({"visit_id": visit["id"], "customer_id": waiting["customer_id"], "explanation": "Matching waiting-list customer placed into the cancelled slot."})
        except ValueError: pass
    return allocations
