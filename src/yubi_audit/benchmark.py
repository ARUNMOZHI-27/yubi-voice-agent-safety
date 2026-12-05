"""Synthetic local throughput benchmark; not a production capacity claim."""
import argparse
import json
import tempfile
import time
from pathlib import Path
from .ingest import load_jsonl
from .engine import audit_batch

def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--calls", type=int, default=10000)
    args = parser.parse_args(argv)
    if args.calls < 1:
        parser.error("--calls must be >= 1")
    sample = {
        "duration_seconds": 60, "status": "completed",
        "transcript": [{"speaker": "user", "text": "Hello"},
                       {"speaker": "agent", "text": "How can I help?"}],
        "required_disclosures": [], "provided_disclosures": [],
        "escalation_required": False, "escalated": False
    }
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "calls.jsonl"
        with path.open("w", encoding="utf-8") as f:
            for i in range(args.calls):
                f.write(json.dumps({"call_id": f"bench-{i}", **sample}) + "\n")
        start = time.perf_counter()
        records, errors = load_jsonl(path)
        report = audit_batch(records, errors)
        elapsed = time.perf_counter() - start
    print(json.dumps({
        "calls": args.calls, "elapsed_seconds": round(elapsed, 6),
        "calls_per_second": round(args.calls / elapsed, 2),
        "input_errors": len(errors), "findings": report["summary"]["total_findings"],
        "note": "Synthetic local benchmark; not production capacity evidence."
    }, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
