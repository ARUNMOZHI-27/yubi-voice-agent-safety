# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** [Your full name]  
**Institution & Roll Identifier:** [College name | Roll number]  
**GitHub Repository Link:** [Public repository URL]  
**Target Commit Hash:** [7–40 character commit SHA]

## 1. Problem Definition

Build a repeatable validation framework that audits autonomous voice-agent calls for policy violations and safety breaches. The challenge specifies a scale of 100,000 daily calls. The system must produce explainable findings, enforce operational invariants, and support testing against adversarial and unseen inputs.

## 2. Solution Approach with Use Case

1. A batch of call records is supplied as JSON Lines.
2. The parser validates each record and rejects malformed input explicitly.
3. Each valid call is checked against operational invariants and modular policy detectors.
4. Findings are assigned stable codes and severity levels.
5. The aggregator creates a JSON report and a process exit code suitable for CI pipelines.

The reference implementation prioritizes deterministic, explainable checks over opaque model-only decisions. This improves reproducibility and makes each finding traceable. The trade-off is reduced coverage for subtle contextual or paraphrased violations.

## 3. User Interface Design

The initial interface is a CLI designed for batch evaluation and automated pipelines. The JSON report is the integration interface for a future dashboard. Raw transcript text is excluded from the report by default to reduce unnecessary exposure of sensitive information.

## 4. System Architecture & Technical Approach

The pipeline consists of JSONL ingestion, schema validation, normalization, invariant checks, policy detectors, and batch aggregation. Each detector returns a stable finding code, severity, and explanation.

Current detectors cover illustrative prohibited-action language, requests to reveal credentials or one-time passwords, unsupported absolute guarantees, missing required disclosures, and missing escalation when escalation is marked as required.

The implementation uses Python's standard library and regular expressions for transparent, deterministic checks. This avoids external dependency and model-version drift. It is a baseline framework; production policy definitions and language coverage require domain-owner validation.

## 5. Invariants, Concurrency & Edge Conditions

The implementation checks:
- call IDs are present and unique within a batch;
- duration is numeric, non-negative, and within the configured maximum;
- status belongs to the supported terminal-state set;
- transcript messages have valid speakers and text;
- required disclosures are present;
- required escalation is recorded.

Tests cover malformed JSON, missing fields, duplicate IDs, negative and excessive durations, unknown statuses, prohibited-action language, sensitive-data requests, missing disclosures, escalation gaps, and clean calls.

The CLI currently processes a batch sequentially. For a horizontally scaled deployment, partition by call ID and use idempotent ingestion plus a durable event store. Cross-worker duplicate detection would require a shared uniqueness constraint or deduplication store.

## 6. Empirical Benchmarks & Performance Metrics

No production-scale benchmark is claimed. Run `python -m yubi_audit.benchmark --calls 10000` to generate a synthetic workload and measure local throughput. Record machine, Python version, call count, and observed elapsed time before adding measured results here. Synthetic throughput does not establish 100,000-call/day production readiness.

## 7. Trade-Off Analysis & Scalability Limits

The rule-based pipeline is fast, explainable, and reproducible, but has limited semantic coverage and can produce false positives or false negatives. At 10× data scale, likely bottlenecks include transcript parsing, regex scans over long transcripts, and centralized deduplication. Remediation includes streaming ingestion, partitioned workers, bounded transcript sizes, asynchronous queues, and a shared idempotency store. Any classifier or LLM layer should be separately evaluated, versioned, monitored, and prevented from overriding hard safety invariants.

## 8. AI Assistance Audit Log

AI development assistance: OpenAI ChatGPT (GPT-6) was used to help scaffold the project structure, draft documentation, and propose test cases. The implementation must be reviewed and tested by the candidate before submission.

Example of a potential AI-generated defect considered during validation: a naïve substring detector can flag harmless negated text (for example, “I will not share your password”) as a credential-disclosure violation. The implementation therefore checks targeted disclosure patterns and includes a negative test. Review and extend this audit log with the actual tools used and any real defects you discover while validating the repository.
