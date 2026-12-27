import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.database.postgres import init_db, SessionLocal, Customer, Technician, Visit, WaitingList, TechnicianSchedule
from app.database.store import Store

if __name__ == "__main__":
    init_db()
    data = Store()
    with SessionLocal.begin() as db:
        for item in data.customers:
            db.merge(Customer(id=item["id"], name=item["name"], phone=item["phone"], do_not_call=item["do_not_call"]))
        for item in data.technicians:
            db.merge(Technician(id=item["id"], name=item["name"], skills=",".join(item["skills"]), active=True))
        for item in data.visits:
            db.merge(Visit(id=item["id"], customer_id=item["customer_id"], technician_id=item["technician_id"], visit_date=item["visit_date"], time_slot=item["time_slot"], appliance_type=item["appliance_type"], status=item["status"]))
        for item in data.waiting_list:
            db.merge(WaitingList(id=item["id"], customer_id=item["customer_id"], appliance_type=item["appliance_type"], preferred_time_slot=item["preferred_time_slot"], status=item["status"]))
        slot_names = ["morning", "afternoon", "evening", "late"]
        for technician_index, technician in enumerate(data.technicians):
            for slot_index, slot in enumerate(slot_names):
                booked = any(v["technician_id"] == technician["id"] and v["time_slot"] == slot for v in data.visits)
                db.merge(TechnicianSchedule(id=technician_index * len(slot_names) + slot_index + 1, technician_id=technician["id"], visit_date=data.visits[0]["visit_date"], time_slot=slot, available=not booked))
    print("Created schema and seeded demo customers, technicians, tomorrow visits, waiting list and technician slots.")
