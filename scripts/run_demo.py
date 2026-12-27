import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
from app.database.store import store
from app.agents.orchestrator import run_workflow
from app.rag.knowledge_base import retrieve

if __name__ == "__main__":
    print(run_workflow(store, "C001", "1", "Mere refrigerator mein cooling nahi ho rahi. Mera ghar bus stand ke paas hai. Mujhe dopahar ka time chahiye."))
    print(retrieve("What is the refrigerator inspection price?"))
