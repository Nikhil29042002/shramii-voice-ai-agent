# Workflow

1. Calling node validates customer and interprets keypad, no-answer and opt-out events.
2. Confirm or reschedule responses can route into detail collection.
3. The Pydantic extractor identifies appliance, issue, landmark, slot, language and safety signals. Missing or ambiguous details trigger a clarification and human escalation.
4. The decision node applies safety rules first, then checks technician skills and unique availability.
5. Unsupported RAG questions produce an explicit unknown response and create a human escalation.
6. Events are retained in demo memory. MongoDB receives records only when configured and reachable; PostgreSQL schema is supplied for relational persistence.

No real calls or speech recognition are performed. Call simulation is text based.
