import json
from pathlib import Path
from .models import CallRecord

def load_jsonl(path: str | Path) -> tuple[list[CallRecord], list[dict]]:
    records: list[CallRecord] = []
    errors: list[dict] = []
    with open(path, "r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                raw = json.loads(line)
                if not isinstance(raw, dict):
                    raise ValueError("each JSONL line must be an object")
                records.append(CallRecord.from_dict(raw))
            except (json.JSONDecodeError, ValueError) as exc:
                errors.append({"line": line_number, "error": str(exc)})
    return records, errors
