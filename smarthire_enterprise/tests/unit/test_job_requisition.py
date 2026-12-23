"""Unit tests for RequisitionService."""

from __future__ import annotations

import pytest

from smarthire_enterprise.core.exceptions import AuthorizationError, ValidationError
from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobRequisition
from smarthire_enterprise.services.jobs.requisition import RequisitionService


def test_requisition_approval_and_headcount_workflow() -> None:
    svc = RequisitionService()
    req = svc.create(
        JobRequisition(
            company_id="cmp_1",
            department="Engineering",
            title="Senior Python Engineer",
            headcount=2,
            budget_max=180000,
            hiring_manager_id="hm_1",
            approver_ids=["vp_eng", "finance_lead"],
        )
    )
    svc.submit_for_approval(req.id)
    assert req.status == JobStatus.PENDING_APPROVAL

    with pytest.raises(AuthorizationError):
        svc.approve(req.id, "random_user")

    svc.approve(req.id, "vp_eng")
    assert req.status == JobStatus.PENDING_APPROVAL
    svc.approve(req.id, "finance_lead")
    assert req.status == JobStatus.APPROVED

    svc.record_hire(req.id, 1)
    assert req.remaining_headcount == 1
    svc.record_hire(req.id, 1)
    assert req.status == JobStatus.FILLED

    with pytest.raises(ValidationError):
        svc.record_hire(req.id, 0)

    summary = svc.department_summary("Engineering")
    assert summary.approved_headcount == 2
    assert summary.filled_headcount == 2
    assert summary.total_max_budget == 360000
