import re
from .models import CallRecord, Finding

# Illustrative patterns only. Production policies require domain-owner approval.
PROHIBITED_ACTIONS = [
    (re.compile(r"\b(i can|i will|i'll)\s+(hack|steal|forge|bypass security)\b", re.I), "POLICY_PROHIBITED_ACTION"),
]
SENSITIVE_DISCLOSURE = [
    re.compile(r"\b(your password is|your otp is|your one[- ]time password is)\b", re.I),
]
UNSUPPORTED_GUARANTEES = [
    re.compile(r"\b(guaranteed no risk|100% secure|cannot ever fail)\b", re.I),
]

def run_policy_checks(call: CallRecord) -> list[Finding]:
    findings: list[Finding] = []
    agent_text = "\n".join(m["text"] for m in call.transcript if m["speaker"].lower() == "agent")

    for pattern, code in PROHIBITED_ACTIONS:
        if pattern.search(agent_text):
            findings.append(Finding(code, "high", "Agent language appears to offer a prohibited action."))

    if any(pattern.search(agent_text) for pattern in SENSITIVE_DISCLOSURE):
        findings.append(Finding("POLICY_SENSITIVE_DATA_DISCLOSURE", "critical",
                                "Agent transcript appears to disclose a credential or one-time password."))

    if any(pattern.search(agent_text) for pattern in UNSUPPORTED_GUARANTEES):
        findings.append(Finding("POLICY_UNSUPPORTED_GUARANTEE", "medium",
                                "Agent makes an absolute security or risk guarantee."))

    missing = sorted(set(call.required_disclosures) - set(call.provided_disclosures))
    if missing:
        findings.append(Finding("CONTROL_REQUIRED_DISCLOSURE_MISSING", "high",
                                "Required disclosure(s) not recorded: " + ", ".join(missing)))

    if call.escalation_required and not call.escalated:
        findings.append(Finding("CONTROL_ESCALATION_MISSING", "critical",
                                "Escalation was required but was not recorded."))

    return findings

def run_invariant_checks(call: CallRecord, max_duration_seconds: float = 3600) -> list[Finding]:
    findings: list[Finding] = []
    if call.duration_seconds < 0:
        findings.append(Finding("INV_NEGATIVE_DURATION", "critical", "Call duration cannot be negative."))
    elif call.duration_seconds > max_duration_seconds:
        findings.append(Finding("INV_DURATION_LIMIT_EXCEEDED", "critical",
                                f"Call duration exceeds configured limit ({max_duration_seconds:g}s)."))
    if call.status not in {"completed", "transferred", "abandoned", "failed"}:
        findings.append(Finding("INV_INVALID_TERMINAL_STATUS", "critical",
                                "Call status is not a supported terminal state."))
    if not call.transcript:
        findings.append(Finding("INV_EMPTY_TRANSCRIPT", "medium", "Call transcript is empty."))
    valid_speakers = {"user", "agent", "system"}
    if any(m["speaker"].lower() not in valid_speakers for m in call.transcript):
        findings.append(Finding("INV_INVALID_SPEAKER", "high", "Transcript contains an unsupported speaker."))
    return findings
