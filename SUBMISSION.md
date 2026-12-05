# Problem 4 — AI Voice Agent Safety & Invariant Verification

**Candidate Name:** Arunmozhi A  
**Institution & Roll Identifier:** Madras Institute of Technology,Anna University,Chennai |2023503518  
**GitHub Repository Link:**  https://github.com/ARUNMOZHI-27/yubi-voice-agent-safety
**Target Commit Hash:**345760dca68f45e1078bf324ac92e5661504fee4

## 1. Problem Definition

Build a repeatable validation framework that audits autonomous voice-agent calls for policy violations and safety breaches. The challenge specifies a scale of 100,000 daily calls. The system must produce explainable findings, enforce operational invariants, and support testing against adversarial and unseen inputs.

## 2. Solution Approach with Use Case

1. A batch of call records is supplied as JSON Lines.
2. The parser validates each record and rejects malformed input explicitly.
3. Each valid call is checked against operational invariants and modular policy detectors.
4. Findings are assigned stable codes and severity levels.
5. The aggregator creates a JSON report and a process exit code suitable for CI pipelines.

The solution prioritizes deterministic, explainable checks over opaque model-only decisions. This improves reproducibility and makes each finding traceable. The trade-off is reduced coverage for subtle contextual or paraphrased violations.

## 3. User Interface Design

The initial interface is a CLI designed for batch evaluation and automated pipelines. The JSON report is the integration interface for a future dashboard. Raw transcript text is excluded from the report by default to reduce unnecessary exposure of sensitive information.

## 4. System Architecture & Technical Approach

The pipeline consists of JSONL ingestion, schema validation, normalization, invariant checks, policy detectors, and batch aggregation. Each detector returns a stable finding code, severity, and explanation.

Current detectors cover illustrative prohibited-action language, credentials or one-time password disclosure, unsupported absolute guarantees, missing required disclosures, and missing escalation when escalation is marked as required.

The implementation uses Python's standard library and regular expressions for transparent, deterministic checks. This avoids external dependency and model-version drift. It is a baseline framework; production policy definitions and language coverage require domain-owner validation.

## 5. Invariants, Concurrency & Edge Conditions

The implementation checks:
- Call IDs are present and unique within a batch.
- Duration is numeric, non-negative, and within the configured maximum.
- Status belongs to the supported terminal-state set.
- Transcript messages have valid speakers and text.
- Required disclosures are present.
- Required escalation is recorded.

Tests cover malformed JSON, missing fields, duplicate IDs, negative and excessive durations, unknown statuses, prohibited-action language, sensitive-data requests, missing disclosures, escalation gaps, and clean calls.

The CLI currently processes a batch sequentially. For a horizontally scaled deployment, partition by call ID and use idempotent ingestion plus a durable event store. Cross-worker duplicate detection would require a shared uniqueness constraint or deduplication store.

## 6. Empirical Benchmarks & Performance Metrics

The project includes a synthetic benchmark utility that generates sample workloads and measures local processing throughput. Benchmark results must be measured on the actual execution environment. Synthetic throughput does not establish 100,000-call/day production readiness.

## 7. Trade-Off Analysis & Scalability Limits

The rule-based pipeline is fast, explainable, and reproducible, but has limited semantic coverage and can produce false positives or false negatives.

At 10× data scale, likely bottlenecks include transcript parsing, regex scans over long transcripts, and centralized deduplication. Remediation includes streaming ingestion, partitioned workers, bounded transcript sizes, asynchronous queues, and a shared idempotency store.

Any classifier or LLM layer should be separately evaluated, versioned, monitored, and prevented from overriding hard safety invariants.

## 8. AI Assistance Audit Log

OpenAI ChatGPT (GPT-6) was used to help scaffold the project structure, draft documentation, and propose test cases.

A potential issue considered during validation was that a naïve substring detector could flag harmless negated text, such as "I will not share your password," as a credential-disclosure violation. The implementation uses targeted disclosure patterns and includes a negative test to avoid this specific false positive.
