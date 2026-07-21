from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


REQUIREMENTS = {
    "fraud_card_not_present": (
        "customer_authentication_log",
        "device_fingerprint",
        "merchant_descriptor",
        "customer_contact_history",
    ),
    "goods_not_received": (
        "merchant_descriptor",
        "delivery_tracking",
        "customer_contact_history",
    ),
    "duplicate_processing": (
        "original_authorization",
        "duplicate_transaction_reference",
        "ledger_posting_trace",
    ),
    "credit_not_processed": (
        "refund_policy",
        "customer_contact_history",
        "ledger_posting_trace",
    ),
}


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    card_id: str
    merchant_name: str
    amount: Decimal
    currency: str
    authorized_on: date
    settled_on: date | None


@dataclass(frozen=True)
class Dispute:
    dispute_id: str
    transaction_id: str
    reason_code: str
    opened_on: date
    response_due_on: date
    customer_statement: str


@dataclass(frozen=True)
class EvidenceArtifact:
    artifact_type: str
    reference: str
    collected_on: date
    verified: bool = True


@dataclass(frozen=True)
class EvidencePackage:
    dispute_id: str
    status: str
    required_artifacts: tuple[str, ...]
    present_artifacts: tuple[str, ...]
    missing_artifacts: tuple[str, ...]
    next_actions: tuple[str, ...]
    summary: dict[str, str]


class EvidenceBuilder:
    def build(
        self,
        dispute: Dispute,
        transaction: Transaction,
        artifacts: list[EvidenceArtifact],
        today: date,
    ) -> EvidencePackage:
        if dispute.transaction_id != transaction.transaction_id:
            raise ValueError("dispute transaction does not match transaction")
        if dispute.reason_code not in REQUIREMENTS:
            raise ValueError(f"unsupported dispute reason {dispute.reason_code}")

        required = REQUIREMENTS[dispute.reason_code]
        present = tuple(
            sorted({artifact.artifact_type for artifact in artifacts if artifact.verified})
        )
        missing = tuple(artifact for artifact in required if artifact not in present)
        next_actions: list[str] = []

        if today > dispute.response_due_on:
            status = "expired"
            next_actions.append("escalate:deadline-missed")
        elif missing:
            status = "needs_evidence"
            next_actions.extend(f"collect:{artifact}" for artifact in missing)
        else:
            status = "ready_to_submit"
            next_actions.append("submit-to-processor")

        if (dispute.response_due_on - today).days <= 2 and status != "expired":
            next_actions.append("priority:deadline-near")

        return EvidencePackage(
            dispute_id=dispute.dispute_id,
            status=status,
            required_artifacts=required,
            present_artifacts=present,
            missing_artifacts=missing,
            next_actions=tuple(next_actions),
            summary={
                "transaction_id": transaction.transaction_id,
                "merchant": transaction.merchant_name,
                "amount": f"{transaction.amount} {transaction.currency}",
                "reason_code": dispute.reason_code,
                "customer_statement": dispute.customer_statement,
            },
        )
