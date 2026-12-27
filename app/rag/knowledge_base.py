from pathlib import Path
from app.database.store import store

DOCS = {
"faq.md": """# Repair FAQ\n1. How do I book a repair? Contact support with appliance, issue and address.\n2. What should I prepare? Keep model and purchase details available.\n3. Do technicians carry parts? Common parts may be carried; availability is confirmed after diagnosis.\n4. How long does a visit take? Duration depends on diagnosis and repair.\n5. Can I reschedule? Request a new available slot through support.\n6. Can I cancel? Contact support before dispatch.\n7. Is the visit confirmed? Confirmation is sent after scheduling.\n8. Do you service refrigerators? Yes, refrigerator repair is supported.\n9. Do you service washing machines? Yes, washing machine repair is supported.\n10. What if there is smoke? Stop using the appliance and contact emergency support.\nWarranty: Workmanship warranty is 30 days; parts follow manufacturer terms. Policies: Prices are confirmed after diagnosis; no price is guaranteed here.\n""",
"price_list.md": """# Mock service price list\nDiagnostic visit: ₹299 (mock demo price). Refrigerator inspection: ₹399 (mock). Washing machine inspection: ₹349 (mock). AC inspection: ₹499 (mock). Microwave inspection: ₹299 (mock). Parts and additional labor require technician diagnosis. These are mock prices for this demo only. Cancellation and rescheduling: request at least 4 hours before the visit when possible.\n""",
"services.md": """# Appliance repair service entries\n1. Refrigerator cooling diagnosis.\n2. Refrigerator compressor inspection.\n3. Refrigerator thermostat inspection.\n4. Washing machine leak diagnosis.\n5. Washing machine spin-cycle inspection.\n6. Air conditioner cooling diagnosis.\n7. Air conditioner filter and airflow inspection.\n8. Microwave heating diagnosis.\n9. Microwave door and latch inspection.\n10. Appliance electrical safety inspection.\n"""
}


def retrieve(query: str, customer_id: str | None = None):
    q = query.casefold()
    if any(term in q for term in ("how much", "total cost", "repair cost", "final cost", "replacement cost")) and not any(term in q for term in ("inspection price", "diagnostic price", "inspection cost")):
        store.escalate(customer_id, None, "Exact repair price is not available in the mock price list", query)
        return {"answer": "I do not have the final repair cost in the available service documents. The listed mock amounts cover inspections only; I have sent your question to a human support operator.", "sources": [], "escalated": True, "mode": "keyword demo retrieval"}
    hits = []
    for name, text in DOCS.items():
        terms = set(q.split())
        score = sum(1 for term in terms if len(term) > 3 and term in text.casefold())
        if score >= 2 or ("warranty" in q and name == "faq.md"): hits.append((score, name, text))
    hits.sort(reverse=True)
    if not hits:
        store.escalate(customer_id, None, "RAG knowledge base has no supported answer", query)
        return {"answer": "I do not have that information in the available service documents. I have sent the question to a human support operator.", "sources": [], "escalated": True, "mode": "keyword demo retrieval"}
    _, name, text = hits[0]
    snippets = [line.lstrip("# ") for line in text.splitlines() if any(term in line.casefold() for term in q.split() if len(term) > 3)]
    return {"answer": " ".join(snippets[:2]) or "The service documents do not contain a direct answer to that question.", "sources": [name], "escalated": False, "mode": "keyword demo retrieval"}
