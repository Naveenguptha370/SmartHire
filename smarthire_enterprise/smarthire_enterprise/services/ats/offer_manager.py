"""Employment offer generation, approval chain, total-comp calculation, and e-sign lifecycle."""

from __future__ import annotations

from datetime import datetime, timezone

from smarthire_enterprise.core.exceptions import (
    AuthorizationError,
    NotFoundError,
    WorkflowTransitionError,
)
from smarthire_enterprise.models.ats import EmploymentOffer
from smarthire_enterprise.models.base import utc_now
from smarthire_enterprise.models.enums import OfferStatus


class OfferManagerService:
    """Manages offer creation, approval workflows, candidate responses, and offer letters."""

    def __init__(self) -> None:
        self._offers: dict[str, EmploymentOffer] = {}

    def create_offer(self, offer: EmploymentOffer) -> EmploymentOffer:
        """Register a draft EmploymentOffer."""
        self._offers[offer.id] = offer
        return offer

    def get_offer(self, offer_id: str) -> EmploymentOffer:
        """Retrieve an offer by ID."""
        if offer_id not in self._offers:
            raise NotFoundError(f"EmploymentOffer {offer_id} not found")
        return self._offers[offer_id]

    @staticmethod
    def calculate_year_one_total_comp(offer: EmploymentOffer) -> int:
        """Compute Year-1 cash compensation (base + target bonus + sign-on)."""
        bonus = int(round(offer.base_salary * (offer.bonus_target_pct / 100.0)))
        return offer.base_salary + bonus + offer.sign_on_bonus

    def submit_for_approval(self, offer_id: str) -> EmploymentOffer:
        """Submit draft offer for internal compensation approval."""
        offer = self.get_offer(offer_id)
        if offer.status != OfferStatus.DRAFT:
            raise WorkflowTransitionError("Only DRAFT offers can be submitted for approval")
        if not offer.approver_ids:
            offer.status = OfferStatus.EXTENDED
        else:
            offer.status = OfferStatus.PENDING_APPROVAL
        offer.bump_version()
        offer.touch()
        return offer

    def approve_offer(self, offer_id: str, approver_id: str) -> EmploymentOffer:
        """Record an approver signature and extend once all approvers approve."""
        offer = self.get_offer(offer_id)
        if offer.status != OfferStatus.PENDING_APPROVAL:
            raise WorkflowTransitionError("Offer is not pending approval")
        if approver_id not in offer.approver_ids:
            raise AuthorizationError(f"User {approver_id} is not an offer approver")
        if approver_id not in offer.approved_by:
            offer.approved_by.append(approver_id)
        if set(offer.approver_ids).issubset(set(offer.approved_by)):
            offer.status = OfferStatus.EXTENDED
        offer.bump_version()
        offer.touch()
        return offer

    def accept_offer(self, offer_id: str, *, now: datetime | None = None) -> EmploymentOffer:
        """Candidate accepts and e-signs an extended offer before expiration."""
        ts = now or utc_now()
        offer = self.get_offer(offer_id)
        if offer.status not in {OfferStatus.EXTENDED, OfferStatus.NEGOTIATING}:
            raise WorkflowTransitionError("Only EXTENDED or NEGOTIATING offers can be accepted")
        exp = offer.expires_at.replace(tzinfo=timezone.utc) if offer.expires_at.tzinfo is None else offer.expires_at
        if ts > exp:
            offer.status = OfferStatus.EXPIRED
            offer.touch()
            raise WorkflowTransitionError("Offer has expired")
        offer.status = OfferStatus.ACCEPTED
        offer.signed_by_candidate_at = ts
        offer.bump_version()
        offer.touch()
        return offer

    def decline_offer(self, offer_id: str) -> EmploymentOffer:
        """Candidate declines an extended offer."""
        offer = self.get_offer(offer_id)
        if offer.status not in {OfferStatus.EXTENDED, OfferStatus.NEGOTIATING}:
            raise WorkflowTransitionError("Offer cannot be declined in current state")
        offer.status = OfferStatus.DECLINED
        offer.bump_version()
        offer.touch()
        return offer

    def render_offer_letter_markdown(
        self,
        offer: EmploymentOffer,
        *,
        candidate_name: str,
        job_title: str,
        company_name: str,
    ) -> str:
        """Render a formal Markdown employment offer letter."""
        total_comp = self.calculate_year_one_total_comp(offer)
        return (
            f"# Employment Offer — {company_name}\n\n"
            f"Dear **{candidate_name}**,\n\n"
            f"We are pleased to offer you the position of **{job_title}** at **{company_name}**.\n\n"
            f"- **Base Salary:** {offer.currency} {offer.base_salary:,} / year\n"
            f"- **Target Bonus:** {offer.bonus_target_pct:.1f}%\n"
            f"- **Sign-On Bonus:** {offer.currency} {offer.sign_on_bonus:,}\n"
            f"- **Equity Grant:** {offer.equity_shares:,} shares\n"
            f"- **Estimated Year-1 Cash Compensation:** {offer.currency} {total_comp:,}\n"
            f"- **Proposed Start Date:** {offer.start_date_iso}\n"
        )
