import json
import sys
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "data" / "training_examples.jsonl"
with path.open(encoding="utf-8") as handle:
    rows = [json.loads(line) for line in handle if line.strip()]
assert len(rows) == 10, f"Expected 10 records, found {len(rows)}"
assert all({"input_text", "detected_intent", "extracted_json"} <= row.keys() for row in rows)
print(f"Valid JSONL: {len(rows)} records")
