import argparse
import json
import sys
from pathlib import Path
from .ingest import load_jsonl
from .engine import audit_batch

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audit voice-agent calls for safety policies and invariants.")
    parser.add_argument("--input", required=True, help="Input JSONL file")
    parser.add_argument("--output", required=True, help="Output JSON report path")
    args = parser.parse_args(argv)

    try:
        records, errors = load_jsonl(args.input)
        report = audit_batch(records, errors)
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        summary = report["summary"]
        print(f"Calls: {summary['calls_processed']} | Findings: {summary['total_findings']} | "
              f"Input errors: {summary['input_error_count']}")
        print(f"Report written to: {output}")
        if errors:
            return 1
        return 2 if summary["critical_finding_count"] else 0
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
