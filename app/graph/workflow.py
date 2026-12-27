"""LangGraph workflow when installed; an equivalent deterministic fallback is always available."""
try:
    from langgraph.graph import StateGraph, END
    from app.agents.state import AgentState
    from app.agents.calling_agent import process_call
    from app.agents.detail_agent import extract_details
    from app.agents.decision_agent import decide
    from app.database.store import store

    def calling(state):
        result = process_call(store, state["customer_id"], state.get("keypad_input"), state.get("response_text"), state.get("no_answer", False))
        return {"call": result}
    def details(state):
        parsed = extract_details(state.get("response_text", ""))
        return {"details": parsed.model_dump()}
    def decision(state):
        from app.schemas.models import ExtractedDetails
        item = ExtractedDetails.model_validate(state["details"])
        v = state.get("call", {}).get("visit")
        return {"decision": decide(store, state["customer_id"], v.get("id") if v else None, item, state.get("response_text", ""))}
    def route(state): return "details" if state.get("call", {}).get("outcome") in ("confirmed", "reschedule_requested") and state.get("response_text") else END
    graph = StateGraph(AgentState)
    graph.add_node("calling", calling); graph.add_node("details", details); graph.add_node("decision", decision)
    graph.set_entry_point("calling"); graph.add_conditional_edges("calling", route, {"details": "details", END: END})
    graph.add_edge("details", "decision"); graph.add_edge("decision", END)
    workflow = graph.compile()
except ImportError:
    workflow = None
