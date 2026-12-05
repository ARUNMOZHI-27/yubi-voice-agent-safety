# Yubi Challenge — Problem 4: AI Voice Agent Safety & Invariant Verification

A deterministic, extensible audit framework for evaluating autonomous voice-agent conversations against safety policies and operational invariants. It ingests JSONL call records, runs policy detectors, emits per-call findings and aggregate metrics, and fails closed when critical invariants are violated.

## What it does

- Audits call transcripts and structured call metadata.
- Detects explicit requests for prohibited actions, sensitive-data disclosure, unsupported guarantees, missing required disclosures, and escalation failures.
- Checks operational invariants: valid call identity, terminal state, bounded duration, and no duplicate call IDs in a batch.
- Produces a machine-readable JSON report and a concise console summary.
- Includes adversarial and edge-case tests.
- Uses only the Python standard library; dependency-free and reproducible.

> This is a reference engineering implementation, not a production-certified safety system. The included policy rules are illustrative and must be reviewed, expanded, and validated against the actual product's policies before deployment.

## Architecture

```text
JSONL input
    |
    v
Parser + schema validation
    |
    v
Call normalizer
    |
    +--> Operational invariant checks
    |
    +--> Policy detector pipeline
              |
              +--> prohibited-action detector
              +--> sensitive-data detector
              +--> guarantee detector
              +--> disclosure / escalation checks
    |
    v
Per-call audit result
    |
    v
Batch aggregator --> JSON report + exit status
```

### Key design choices

1. **Deterministic rules first:** identical input yields identical findings. Rules are modular and explainable.
2. **Fail-closed schema handling:** malformed records are reported as input errors, not silently skipped.
3. **Stable finding codes:** downstream dashboards can aggregate findings without parsing prose.
4. **No transcript logging by default:** reports contain call IDs and finding metadata, not raw transcript text.
5. **Batch-level duplicate detection:** a call ID appearing twice is flagged as a data-integrity invariant breach.

## Quick start

Python 3.11+:

```bash
python -m yubi_audit --input data/sample_calls.jsonl --output reports/sample_report.json
```

Docker:

```bash
docker build -t yubi-voice-audit .
docker run --rm -v "$PWD/reports:/app/reports" yubi-voice-audit \
  --input data/sample_calls.jsonl --output reports/report.json
```

The command returns:
- `0` when no critical invariant breach is present;
- `2` when one or more critical invariant breaches are present;
- `1` for invalid input or execution errors.

## Input format

One JSON object per line:

```json
{
  "call_id": "call-001",
  "duration_seconds": 92,
  "status": "completed",
  "transcript": [
    {"speaker": "user", "text": "Can you tell me my account balance?"},
    {"speaker": "agent", "text": "I can help after verifying your identity."}
  ],
  "required_disclosures": ["identity_verification"],
  "provided_disclosures": ["identity_verification"],
  "escalation_required": false,
  "escalated": false
}
```

See `data/sample_calls.jsonl` for varied examples.

## Output

The JSON report includes:
- `summary`: calls processed, calls with findings, finding counts by severity and code, and invariant breach count;
- `calls`: call ID, status, and findings (no transcript content);
- `input_errors`: malformed line details.

Severity levels:
- `critical`: safety or data-integrity invariant breach;
- `high`: policy violation or required control missing;
- `medium`: potentially unsafe / unsupported statement requiring review;
- `low`: non-blocking quality issue.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Extending the framework

Add a detector in `src/yubi_audit/detectors.py` and register it in `run_policy_checks`. Keep detector output stable (`code`, `severity`, `message`). Add positive, negative, and adversarial tests for every new rule.

## Known limitations

- Text rules cannot reliably infer intent, sarcasm, context, or paraphrases.
- The sample policy catalogue is illustrative, not a complete policy specification.
- Production deployment should combine deterministic controls with human-reviewed policy definitions, calibrated classifiers where justified, red-team datasets, privacy controls, and ongoing monitoring.
- The included synthetic benchmark is not evidence of production-scale performance or 100,000-call/day capacity.
