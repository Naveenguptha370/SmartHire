"""Unit tests for BackgroundCheckService and OnboardingChecklistService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import ValidationError
from smarthire_enterprise.services.onboarding.background_check import BackgroundCheckService
from smarthire_enterprise.services.onboarding.checklist import OnboardingChecklistService


def test_background_check_and_onboarding_readiness() -> None:
    bgc = BackgroundCheckService()
    case = bgc.initiate_case(candidate_id="c1", offer_id="ofr_1", check_types=("employment", "criminal"))

    with pytest.raises(ValidationError, match="consent"):
        bgc.update_item(case.id, "employment", "CLEARED")

    bgc.record_consent(case.id)
    bgc.update_item(case.id, "employment", "CLEARED")
    bgc.update_item(case.id, "criminal", "CLEARED")
    assert case.overall_status == "CLEARED"

    ob = OnboardingChecklistService()
    plan = ob.create_plan(candidate_id="c1", department="Engineering", start_date_iso="2026-08-15")
    assert plan.day_one_ready is False
    for task in plan.tasks:
        if task.is_required_for_day_one:
            ob.complete_task(plan.id, task.id)
    assert plan.day_one_ready is True
    assert plan.completion_pct > 60.0
