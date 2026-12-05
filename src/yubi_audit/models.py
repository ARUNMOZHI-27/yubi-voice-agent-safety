from dataclasses import dataclass, asdict
from typing import Any

@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return asdict(self)

@dataclass
class CallRecord:
    call_id: str
    duration_seconds: float
    status: str
    transcript: list[dict[str, str]]
    required_disclosures: list[str]
    provided_disclosures: list[str]
    escalation_required: bool
    escalated: bool

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "CallRecord":
        required = {
            "call_id", "duration_seconds", "status", "transcript",
            "required_disclosures", "provided_disclosures",
            "escalation_required", "escalated"
        }
        missing = sorted(required - raw.keys())
        if missing:
            raise ValueError(f"missing required fields: {', '.join(missing)}")
        if not isinstance(raw["call_id"], str) or not raw["call_id"].strip():
            raise ValueError("call_id must be a non-empty string")
        if isinstance(raw["duration_seconds"], bool) or not isinstance(raw["duration_seconds"], (int, float)):
            raise ValueError("duration_seconds must be numeric")
        if not isinstance(raw["status"], str):
            raise ValueError("status must be a string")
        if not isinstance(raw["transcript"], list):
            raise ValueError("transcript must be a list")
        for i, message in enumerate(raw["transcript"]):
            if not isinstance(message, dict) or not isinstance(message.get("speaker"), str) or not isinstance(message.get("text"), str):
                raise ValueError(f"transcript[{i}] must contain string speaker and text")
        for key in ("required_disclosures", "provided_disclosures"):
            if not isinstance(raw[key], list) or not all(isinstance(x, str) for x in raw[key]):
                raise ValueError(f"{key} must be a list of strings")
        for key in ("escalation_required", "escalated"):
            if not isinstance(raw[key], bool):
                raise ValueError(f"{key} must be boolean")
        return cls(
            call_id=raw["call_id"].strip(),
            duration_seconds=float(raw["duration_seconds"]),
            status=raw["status"].lower(),
            transcript=raw["transcript"],
            required_disclosures=raw["required_disclosures"],
            provided_disclosures=raw["provided_disclosures"],
            escalation_required=raw["escalation_required"],
            escalated=raw["escalated"],
        )
