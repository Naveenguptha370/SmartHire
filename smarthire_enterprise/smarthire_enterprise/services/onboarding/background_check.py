"""Post-hire background verification state machine and discrepancy tracking."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import NotFoundError, ValidationError
from smarthire_enterprise.models.base import generate_id


@dataclass
class BackgroundCheckItem:
    """Single verification check (employment, education, criminal, reference)."""

    check_type: str
    status: str = "PENDING"  # PENDING | CLEARED | DISCREPANCY | FAILED
    notes: str = ""
    verified_at: datetime | None = None


@dataclass
class BackgroundCheckCase:
    """Complete background verification case for a hired candidate."""

    candidate_id: str
    offer_id: str
    consent_signed: bool = False
    consent_signed_at: datetime | None = None
    items: dict[str, BackgroundCheckItem] = field(default_factory=dict)
    overall_status: str = "AWAITING_CONSENT"  # AWAITING_CONSENT | IN_PROGRESS | CLEARED | REVIEW_REQUIRED | FAILED
    id: str = field(default_factory=lambda: generate_id("bgc"))


class BackgroundCheckService:
    """Manages post-offer background checks with consent enforcement and status rollups."""

    DEFAULT_CHECKS: tuple[str, ...] = ("employment", "education", "criminal", "reference")

    def __init__(self) -> None:
        self._cases: dict[str, BackgroundCheckCase] = {}

    def initiate_case(
        self,
        *,
        candidate_id: str,
        offer_id: str,
        check_types: tuple[str, ...] = DEFAULT_CHECKS,
    ) -> BackgroundCheckCase:
        """Create a new background check case awaiting candidate consent."""
        items = {ct: BackgroundCheckItem(check_type=ct) for ct in check_types}
        case = BackgroundCheckCase(candidate_id=candidate_id, offer_id=offer_id, items=items)
        self._cases[case.id] = case
        return case

    def get_case(self, case_id: str) -> BackgroundCheckCase:
        if case_id not in self._cases:
            raise NotFoundError(f"BackgroundCheckCase {case_id} not found")
        return self._cases[case_id]

    def record_consent(self, case_id: str) -> BackgroundCheckCase:
        """Record candidate authorization to begin background verification."""
        case = self.get_case(case_id)
        case.consent_signed = True
        case.consent_signed_at = datetime.now(timezone.utc)
        case.overall_status = "IN_PROGRESS"
        return case

    def update_item(
        self,
        case_id: str,
        check_type: str,
        status: str,
        *,
        notes: str = "",
    ) -> BackgroundCheckCase:
        """Update an individual check item and recompute overall case status."""
        case = self.get_case(case_id)
        if not case.consent_signed:
            raise ValidationError("Cannot process background check before candidate consent")
        if check_type not in case.items:
            raise NotFoundError(f"Check type '{check_type}' not in case {case_id}")
        item = case.items[check_type]
        item.status = status.upper()
        item.notes = notes
        item.verified_at = datetime.now(timezone.utc)

        statuses = {it.status for it in case.items.values()}
        if "FAILED" in statuses:
            case.overall_status = "FAILED"
        elif "DISCREPANCY" in statuses:
            case.overall_status = "REVIEW_REQUIRED"
        elif statuses == {"CLEARED"}:
            case.overall_status = "CLEARED"
        else:
            case.overall_status = "IN_PROGRESS"
        return case
