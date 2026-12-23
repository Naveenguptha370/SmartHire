"""Unit tests for OfferManagerService."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from smarthire_enterprise.core.exceptions import AuthorizationError
from smarthire_enterprise.models.ats import EmploymentOffer
from smarthire_enterprise.models.enums import OfferStatus
from smarthire_enterprise.services.ats.offer_manager import OfferManagerService


def test_offer_approval_acceptance_and_letter() -> None:
    svc = OfferManagerService()
    now = datetime(2026, 7, 1, tzinfo=timezone.utc)
    offer = svc.create_offer(
        EmploymentOffer(
            application_id="app_1",
            job_id="job_1",
            candidate_id="cnd_1",
            base_salary=160000,
            bonus_target_pct=10.0,
            sign_on_bonus=15000,
            equity_shares=5000,
            start_date_iso="2026-08-15",
            expires_at=now + timedelta(days=7),
            approver_ids=["vp_eng", "finance"],
        )
    )
    assert svc.calculate_year_one_total_comp(offer) == 191000

    svc.submit_for_approval(offer.id)
    with pytest.raises(AuthorizationError):
        svc.approve_offer(offer.id, "other")

    svc.approve_offer(offer.id, "vp_eng")
    svc.approve_offer(offer.id, "finance")
    assert offer.status == OfferStatus.EXTENDED

    svc.accept_offer(offer.id, now=now + timedelta(days=1))
    assert offer.status == OfferStatus.ACCEPTED
    assert offer.signed_by_candidate_at is not None

    md = svc.render_offer_letter_markdown(
        offer, candidate_name="Alex Mercer", job_title="Staff Engineer", company_name="TechNova"
    )
    assert "USD 191,000" in md
