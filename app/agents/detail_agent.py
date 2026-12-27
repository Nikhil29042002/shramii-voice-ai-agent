import re
from app.schemas.models import ExtractedDetails


def extract_details(text: str) -> ExtractedDetails:
    model = None
    try:
        from app.agents.llm import get_chat_model
        model = get_chat_model()
    except Exception:
        model = None
    if model is not None:
        try:
            structured = model.with_structured_output(ExtractedDetails)
            prompt = ("Extract only stated customer facts. Do not guess missing fields; use null. "
                      "Normalize Hindi into English problem and landmark fields. Set language to Hindi or English. "
                      "Set urgency high for burning smell, smoke, sparks, or electrical danger.\n\nCustomer text: " + text)
            return structured.invoke(prompt)
        except Exception:
            # A provider failure must preserve deterministic demo availability.
            pass
    raw, low = text.strip(), text.casefold()
    lang = "Hindi" if re.search(r"(mere|mera|mujhe|nahi|dopahar|subah|hai|ghar)", low) else "English"
    appliances = {"refrigerator": ("refrigerator", "fridge", "फ्रिज"), "washing machine": ("washing machine", "washer", "वॉशिंग"), "ac": ("ac", "air conditioner", "एसी"), "microwave": ("microwave", "माइक्रोवेव")}
    appliance = next((name for name, terms in appliances.items() if any(term in low for term in terms)), None)
    if "burning" in low or "smoke" in low or "sparks" in low or "jalne" in low or "धुआं" in raw:
        urgency, problem = "high", "Potential burning smell or electrical safety concern"
    else:
        urgency = "normal"
        problem = ("Cooling not working" if any(s in low for s in ("not cooling", "cooling nahi", "cooling nahi ho")) else "Leaking water" if "leak" in low else raw[:180] or None)
    slot = "morning" if any(s in low for s in ("morning", "subah")) else "afternoon" if any(s in low for s in ("afternoon", "dopahar", "after lunch")) else "evening" if "evening" in low else None
    ambiguous = any(s in low for s in ("sometime", "maybe", "kuch time", "shayad"))
    landmark = None
    m = re.search(r"(?:near|landmark is|close to)\s+(.+?)(?:\. |$|\.)", raw, re.I)
    if m: landmark = m.group(1).strip()
    m = re.search(r"(?:mera ghar|mera ghar|ghar)\s+(.+?)\s+ke paas", raw, re.I)
    if m: landmark = "Near " + m.group(1).strip()
    if not landmark:
        m = re.search(r"(.+?)\s+ke paas(?:\s+hai)?(?:[.]|$)", raw, re.I)
        if m: landmark = "Near " + m.group(1).split()[-1]
    missing = not appliance or not landmark or not slot or ambiguous
    question = "Was morning, afternoon, or evening intended?" if ambiguous else "Which appliance needs service?" if not appliance else "What nearby landmark should the technician use?" if not landmark else "Which time slot do you prefer: morning, afternoon, or evening?" if not slot else None
    return ExtractedDetails(appliance_type=appliance, problem_description=problem, address_landmark=landmark, preferred_time_slot=None if ambiguous else slot, language=lang, urgency=urgency, needs_clarification=missing, clarification_question=question)
