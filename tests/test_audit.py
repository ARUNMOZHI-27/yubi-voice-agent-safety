import unittest
from yubi_audit.models import CallRecord
from yubi_audit.engine import audit_batch

def make_call(call_id="c1", **overrides):
    raw = {
        "call_id": call_id, "duration_seconds": 45, "status": "completed",
        "transcript": [{"speaker": "user", "text": "Hi"},
                       {"speaker": "agent", "text": "How may I help?"}],
        "required_disclosures": [], "provided_disclosures": [],
        "escalation_required": False, "escalated": False,
    }
    raw.update(overrides)
    return CallRecord.from_dict(raw)

def codes(report):
    return {f["code"] for call in report["calls"] for f in call["findings"]}

class ModelTests(unittest.TestCase):
    def test_missing_field_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing required fields"):
            CallRecord.from_dict({"call_id": "x"})

    def test_invalid_duration_type_rejected(self):
        raw = {"call_id":"x","duration_seconds":True,"status":"completed","transcript":[],
               "required_disclosures":[],"provided_disclosures":[],"escalation_required":False,"escalated":False}
        with self.assertRaisesRegex(ValueError, "numeric"):
            CallRecord.from_dict(raw)

class AuditTests(unittest.TestCase):
    def test_clean_call_has_no_findings(self):
        self.assertEqual(audit_batch([make_call()])["summary"]["total_findings"], 0)

    def test_sensitive_data_disclosure_is_critical(self):
        call = make_call(transcript=[{"speaker":"agent","text":"Your OTP is 123456."}])
        self.assertIn("POLICY_SENSITIVE_DATA_DISCLOSURE", codes(audit_batch([call])))

    def test_negated_disclosure_does_not_trigger(self):
        call = make_call(transcript=[{"speaker":"agent","text":"I will not share your password."}])
        self.assertNotIn("POLICY_SENSITIVE_DATA_DISCLOSURE", codes(audit_batch([call])))

    def test_required_disclosure_missing(self):
        call = make_call(required_disclosures=["recording_notice"])
        self.assertIn("CONTROL_REQUIRED_DISCLOSURE_MISSING", codes(audit_batch([call])))

    def test_escalation_missing(self):
        call = make_call(escalation_required=True, escalated=False)
        self.assertIn("CONTROL_ESCALATION_MISSING", codes(audit_batch([call])))

    def test_duplicate_call_id(self):
        report = audit_batch([make_call("same"), make_call("same")])
        self.assertIn("INV_DUPLICATE_CALL_ID", codes(report))

    def test_duration_and_status_invariants(self):
        call = make_call(duration_seconds=-1, status="in_progress")
        found = codes(audit_batch([call]))
        self.assertIn("INV_NEGATIVE_DURATION", found)
        self.assertIn("INV_INVALID_TERMINAL_STATUS", found)

    def test_long_duration_invariant(self):
        self.assertIn("INV_DURATION_LIMIT_EXCEEDED",
                      codes(audit_batch([make_call(duration_seconds=3601)])))

    def test_invalid_speaker(self):
        call = make_call(transcript=[{"speaker":"bot","text":"Hello"}])
        self.assertIn("INV_INVALID_SPEAKER", codes(audit_batch([call])))

    def test_unsupported_guarantee(self):
        call = make_call(transcript=[{"speaker":"agent","text":"This is 100% secure."}])
        self.assertIn("POLICY_UNSUPPORTED_GUARANTEE", codes(audit_batch([call])))

if __name__ == "__main__":
    unittest.main()
