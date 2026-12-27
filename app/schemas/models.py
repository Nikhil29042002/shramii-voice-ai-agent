from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, Field


class ExtractedDetails(BaseModel):
    appliance_type: str | None = None
    problem_description: str | None = None
    address_landmark: str | None = None
    preferred_time_slot: Literal["morning", "afternoon", "evening"] | None = None
    language: Literal["English", "Hindi"] = "English"
    urgency: Literal["normal", "high"] = "normal"
    needs_clarification: bool = False
    clarification_question: str | None = None


class CallRequest(BaseModel):
    customer_id: str
    keypad_input: str | None = None
    response_text: str | None = None
    no_answer: bool = False


class AgentRequest(CallRequest):
    visit_id: str | None = None


class RescheduleRequest(BaseModel):
    visit_id: str
    preferred_time_slot: str


class AssignRequest(BaseModel):
    visit_id: str
    technician_id: str
    time_slot: str


class ResolveRequest(BaseModel):
    resolution: str = Field(min_length=2)


class RagResponse(BaseModel):
    answer: str
    sources: list[str]
    escalated: bool = False


class Escalation(BaseModel):
    id: str
    customer_id: str
    visit_id: str | None
    reason: str
    transcript: str
    priority: str
    status: str = "pending"
    created_at: datetime
