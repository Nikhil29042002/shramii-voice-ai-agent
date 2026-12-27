from typing import TypedDict, Any


class AgentState(TypedDict, total=False):
    customer_id: str
    keypad_input: str
    response_text: str
    no_answer: bool
    call: dict[str, Any]
    details: dict[str, Any]
    decision: dict[str, Any]

