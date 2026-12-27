"""Deterministic demo repository; production adapters are in postgres.py/mongo.py."""
from copy import deepcopy
from datetime import date, datetime, timedelta, timezone
from threading import RLock
from uuid import uuid4


class Store:
    def __init__(self):
        self.lock = RLock()
        self.customers = [
            {"id": f"C{i:03}", "name": name, "phone": f"+91-90000{i:04}", "language": "Hindi" if i % 2 else "English", "do_not_call": False}
            for i, name in enumerate(["Aarav Sharma", "Meera Patel", "Rohan Gupta", "Ananya Rao", "Kabir Singh", "Isha Nair", "Dev Shah", "Sana Khan", "Vikram Joshi", "Nisha Das"], 1)
        ]
        self.customers.extend([
            {"id": f"C{i:03}", "name": name, "phone": f"+91-91111{i:04}", "language": "Hindi" if i % 2 else "English", "do_not_call": False}
            for i, name in zip(range(11, 15), ["Pooja Menon", "Arjun Mehta", "Farah Ali", "Siddharth Roy"])
        ])
        self.technicians = [
            {"id": "T01", "name": "Ravi Kumar", "skills": ["refrigerator", "washing machine"], "available": True},
            {"id": "T02", "name": "Neha Verma", "skills": ["ac", "microwave", "refrigerator"], "available": True},
            {"id": "T03", "name": "Imran Ali", "skills": ["washing machine", "ac", "microwave"], "available": True},
        ]
        slots = ["morning", "afternoon", "evening", "late"]
        appliances = ["refrigerator", "washing machine", "ac", "microwave", "refrigerator", "washing machine", "ac", "microwave", "refrigerator", "washing machine"]
        self.visits = [{"id": f"V{i:03}", "customer_id": f"C{i:03}", "technician_id": f"T{((i-1)%3)+1:02}", "visit_date": str(date.today()+timedelta(days=1)), "time_slot": slots[(i-1)%3], "appliance_type": appliances[i-1], "problem_description": "Routine inspection / repair", "address_landmark": f"Near {['Apollo Pharmacy','Central Bus Stand','City Market'][i%3]}", "status": "scheduled", "call_status": "pending"} for i in range(1, 11)]
        # Spread skill-matched assignments across twelve distinct technician slots.
        occupied = set()
        for idx, visit in enumerate(self.visits):
            visit["time_slot"] = slots[idx // 3]
            technician = next(t for t in self.technicians if visit["appliance_type"] in t["skills"] and (t["id"], visit["time_slot"]) not in occupied)
            visit["technician_id"] = technician["id"]
            occupied.add((technician["id"], visit["time_slot"]))
        self.waiting_list = [{"id": f"W{i:03}", "customer_id": f"C{i+10:03}", "appliance_type": a, "preferred_time_slot": slots[(i-1)%3], "status": "waiting"} for i, a in enumerate(["ac", "refrigerator", "microwave", "washing machine"], 1)]
        self.call_responses, self.escalations, self.events = [], [], []

    def snapshot(self, key):
        with self.lock:
            return deepcopy(getattr(self, key))

    def customer(self, customer_id):
        return next((c for c in self.customers if c["id"] == customer_id), None)

    def visit_for(self, customer_id):
        return next((v for v in self.visits if v["customer_id"] == customer_id and v["visit_date"] == str(date.today()+timedelta(days=1))), None)

    def book(self, visit_id, technician_id, time_slot):
        with self.lock:
            visit = next((v for v in self.visits if v["id"] == visit_id), None)
            if visit is None: raise KeyError("visit not found")
            technician = next((t for t in self.technicians if t["id"] == technician_id), None)
            if technician is None: raise KeyError("technician not found")
            if visit["appliance_type"] not in technician["skills"]: raise ValueError("technician does not have the required appliance skill")
            collision = any(v["id"] != visit_id and v["technician_id"] == technician_id and v["time_slot"] == time_slot and v["visit_date"] == visit["visit_date"] and v["status"] not in ("cancelled",) for v in self.visits)
            if collision: raise ValueError("technician slot already booked")
            visit.update(technician_id=technician_id, time_slot=time_slot, status="scheduled")
            return deepcopy(visit)

    def escalate(self, customer_id, visit_id, reason, transcript, priority="normal"):
        item = {"id": str(uuid4()), "customer_id": customer_id, "visit_id": visit_id, "reason": reason, "transcript": transcript, "priority": priority, "status": "pending", "created_at": datetime.now(timezone.utc).isoformat()}
        with self.lock: self.escalations.append(item)
        try:
            from app.database.mongo import persist_document
            item["mongo_persisted"] = persist_document("escalations", item)
        except Exception:
            item["mongo_persisted"] = False
        return deepcopy(item)


store = Store()
