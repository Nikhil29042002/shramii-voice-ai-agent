import pytest
from app.database.store import Store

def test_seed_is_valid():
    s=Store(); assert len(s.visits)==10 and len(s.technicians)==3 and len(s.waiting_list)==4
    keys=[(v["technician_id"],v["visit_date"],v["time_slot"]) for v in s.visits]; assert len(keys)==len(set(keys))
    assert all(v["appliance_type"] in next(t for t in s.technicians if t["id"]==v["technician_id"])["skills"] for v in s.visits)

def test_booking_conflict_rejected():
    s=Store(); first,second=s.visits[0],s.visits[1]
    with pytest.raises(ValueError): s.book(second["id"],first["technician_id"],first["time_slot"])
