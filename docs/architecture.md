# Architecture

```mermaid
flowchart TD
  UI[Streamlit operations dashboard] --> API[FastAPI]
  SIM[Text call simulator] --> G[LangGraph shared-state workflow]
  API --> G
  G --> C[Calling agent]
  C -->|confirmed / reschedule| D[Detail extraction and clarification]
  C -->|no answer / invalid / opt out| P[(PostgreSQL scheduling records)]
  D --> S[Deterministic decision and scheduler]
  S -->|urgent, unclear, conflict| H[Human escalation queue]
  S --> P
  API --> R[RAG retrieval]
  R --> F[(FAQ and mock price documents)]
  G --> M[(MongoDB optional transcript/event store)]
  API --> UI
```

LangGraph uses a shared typed state and conditional routing. Scheduling decisions are deterministic and guarded by a lock plus a PostgreSQL unique constraint. Demo mode uses seeded in-memory records and clearly reports MongoDB unavailability. The FAISS/Hugging Face ingestion is an optional build step; local demo retrieval uses the bundled FAQ and price text without model downloads.
