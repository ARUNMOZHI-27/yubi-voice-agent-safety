from collections import Counter
from typing import Iterable
from .models import CallRecord, Finding
from .detectors import run_policy_checks, run_invariant_checks

def audit_batch(records: Iterable[CallRecord], input_errors: list[dict] | None = None) -> dict:
    records = list(records)
    seen: set[str] = set()
    results = []
    all_findings: list[Finding] = []

    for call in records:
        findings = run_invariant_checks(call) + run_policy_checks(call)
        if call.call_id in seen:
            findings.append(Finding("INV_DUPLICATE_CALL_ID", "critical",
                                    "Call ID appears more than once in this batch."))
        seen.add(call.call_id)
        all_findings.extend(findings)
        results.append({
            "call_id": call.call_id,
            "status": call.status,
            "findings": [f.to_dict() for f in findings],
        })

    by_severity = Counter(f.severity for f in all_findings)
    by_code = Counter(f.code for f in all_findings)
    critical_invariants = sum(1 for f in all_findings if f.severity == "critical")
    calls_with_findings = sum(1 for r in results if r["findings"])

    return {
        "summary": {
            "calls_processed": len(results),
            "calls_with_findings": calls_with_findings,
            "total_findings": len(all_findings),
            "findings_by_severity": dict(sorted(by_severity.items())),
            "findings_by_code": dict(sorted(by_code.items())),
            "critical_finding_count": critical_invariants,
            "input_error_count": len(input_errors or []),
        },
        "calls": results,
        "input_errors": input_errors or [],
    }
