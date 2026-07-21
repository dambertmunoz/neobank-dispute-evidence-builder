from datetime import date
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from neobank_dispute_evidence import Dispute, EvidenceArtifact, EvidenceBuilder, Transaction


TX = Transaction("txn-1", "card-1", "Acme Store", Decimal("45.00"), "USD", date(2026, 1, 1), date(2026, 1, 2))
DISPUTE = Dispute("disp-1", "txn-1", "fraud_card_not_present", date(2026, 1, 3), date(2026, 1, 15), "I did not make this purchase")


class EvidenceBuilderTests(unittest.TestCase):
    def test_marks_complete_package_ready_to_submit(self):
        package = EvidenceBuilder().build(
            DISPUTE,
            TX,
            [
                EvidenceArtifact("customer_authentication_log", "s3://auth", date(2026, 1, 4)),
                EvidenceArtifact("device_fingerprint", "s3://device", date(2026, 1, 4)),
                EvidenceArtifact("merchant_descriptor", "s3://merchant", date(2026, 1, 4)),
                EvidenceArtifact("customer_contact_history", "s3://contact", date(2026, 1, 4)),
            ],
            date(2026, 1, 10),
        )

        self.assertEqual(package.status, "ready_to_submit")
        self.assertEqual(package.missing_artifacts, ())
        self.assertEqual(package.next_actions, ("submit-to-processor",))

    def test_lists_missing_artifacts_by_reason_code(self):
        package = EvidenceBuilder().build(
            DISPUTE,
            TX,
            [EvidenceArtifact("device_fingerprint", "s3://device", date(2026, 1, 4))],
            date(2026, 1, 10),
        )

        self.assertEqual(package.status, "needs_evidence")
        self.assertIn("customer_authentication_log", package.missing_artifacts)
        self.assertIn("collect:merchant_descriptor", package.next_actions)

    def test_deadline_near_adds_priority_action(self):
        package = EvidenceBuilder().build(
            DISPUTE,
            TX,
            [],
            date(2026, 1, 14),
        )

        self.assertEqual(package.status, "needs_evidence")
        self.assertIn("priority:deadline-near", package.next_actions)

    def test_expired_package_escalates_deadline_miss(self):
        package = EvidenceBuilder().build(DISPUTE, TX, [], date(2026, 1, 16))

        self.assertEqual(package.status, "expired")
        self.assertEqual(package.next_actions, ("escalate:deadline-missed",))


if __name__ == "__main__":
    unittest.main()
