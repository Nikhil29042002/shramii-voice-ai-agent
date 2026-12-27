import pytest
from app.database.store import Store
from app.agents.calling_agent import process_call
from app.agents.detail_agent import extract_details
from app.agents.decision_agent import decide
from app.rag.knowledge_base import retrieve

@pytest.fixture
def fresh(): return Store()

def test_case_1_invalid_key(fresh):
    r=process_call(fresh,"C001","7"); assert r["outcome"]=="invalid" and "press 1" in r["message"] and fresh.call_responses

def test_case_2_no_answer_preserves_visit(fresh):
    before=dict(fresh.visit_for("C001")); r=process_call(fresh,"C001",no_answer=True)
    assert r["outcome"]=="no_answer" and fresh.visit_for("C001")["status"]==before["status"] and fresh.call_responses

def test_case_3_reverses_initial_confirm(fresh):
    r=process_call(fresh,"C001","1","Actually, I will not be home.")
    assert r["outcome"]=="reschedule_requested" and r["visit"]["status"]=="reschedule_requested"

def test_case_4_ambiguous_time(fresh):
    d=extract_details("Come sometime after lunch, maybe.")
    assert d.needs_clarification and d.preferred_time_slot is None and d.clarification_question
    out=decide(fresh,"C001","V001",d,"Come sometime after lunch, maybe."); assert out["action"]=="clarify" and out["escalation"]

def test_case_5_full_slot_no_double_booking(fresh):
    with pytest.raises(ValueError): fresh.book("V004","T02","morning")
    alternate=fresh.book("V004","T02","late")
    assert alternate["technician_id"]=="T02" and alternate["time_slot"]=="late"

def test_case_6_burning_smell_escalates_high(fresh):
    d=extract_details("There is a burning smell from my microwave")
    out=decide(fresh,"C001","V001",d,"There is a burning smell from my microwave")
    assert out["action"]=="human_handoff" and out["escalation"]["priority"]=="high"

def test_case_7_unsupported_price_escalates(fresh):
    out=retrieve("Can you quote the total replacement cost of an imported control board?")
    assert out["escalated"] and "do not have" in out["answer"]
    exact=retrieve("How much will the repair cost?")
    assert exact["escalated"] and "inspection" in exact["answer"]

def test_case_8_opt_out(fresh):
    out=process_call(fresh,"C001",response_text="Do not call me again.")
    assert out["outcome"]=="opted_out" and fresh.customer("C001")["do_not_call"] and fresh.call_responses
