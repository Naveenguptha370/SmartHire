"""Job requisition approval workflow, headcount tracking, and budget validation."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import (
    AuthorizationError,
    NotFoundError,
    ValidationError,
    WorkflowTransitionError,
)
from smarthire_enterprise.models.enums import JobStatus
from smarthire_enterprise.models.job import JobRequisition


@dataclass(frozen=True, slots=True)
class DepartmentHeadcountSummary:
    """Aggregated open and filled headcount metrics for a department."""

    department: str
    total_requisitions: int
    approved_headcount: int
    filled_headcount: int
    remaining_headcount: int
    total_max_budget: int


class RequisitionService:
    """Manages internal job requisitions, multi-approver sign-off, and headcount."""

    def __init__(self) -> None:
        self._requisitions: dict[str, JobRequisition] = {}

    def create(self, requisition: JobRequisition) -> JobRequisition:
        """Register a new draft job requisition."""
        self._requisitions[requisition.id] = requisition
        return requisition

    def get(self, req_id: str) -> JobRequisition:
        """Retrieve a requisition by ID."""
        if req_id not in self._requisitions:
            raise NotFoundError(f"JobRequisition {req_id} not found")
        return self._requisitions[req_id]

    def submit_for_approval(self, req_id: str) -> JobRequisition:
        """Move a DRAFT requisition to PENDING_APPROVAL."""
        req = self.get(req_id)
        if req.status != JobStatus.DRAFT:
            raise WorkflowTransitionError("Only DRAFT requisitions can be submitted for approval")
        if not req.approver_ids:
            raise ValidationError("At least one approver_id is required before submission")
        req.status = JobStatus.PENDING_APPROVAL
        req.bump_version()
        req.touch()
        return req

    def approve(self, req_id: str, approver_id: str) -> JobRequisition:
        """Record an approver's sign-off; transition to APPROVED once all approvers sign."""
        req = self.get(req_id)
        if req.status != JobStatus.PENDING_APPROVAL:
            raise WorkflowTransitionError("Requisition is not pending approval")
        if approver_id not in req.approver_ids:
            raise AuthorizationError(f"User {approver_id} is not a designated approver")
        if approver_id not in req.approved_by:
            req.approved_by.append(approver_id)
        if set(req.approver_ids).issubset(set(req.approved_by)):
            req.status = JobStatus.APPROVED
        req.bump_version()
        req.touch()
        return req

    def reject(self, req_id: str, approver_id: str, reason: str = "") -> JobRequisition:
        """Return a pending requisition to DRAFT with rejection note."""
        req = self.get(req_id)
        if req.status != JobStatus.PENDING_APPROVAL:
            raise WorkflowTransitionError("Only pending requisitions can be rejected")
        if approver_id not in req.approver_ids:
            raise AuthorizationError(f"User {approver_id} is not a designated approver")
        req.status = JobStatus.DRAFT
        req.approved_by.clear()
        if reason:
            req.justification = f"{req.justification}\n[Rejected by {approver_id}: {reason}]".strip()
        req.bump_version()
        req.touch()
        return req

    def record_hire(self, req_id: str, count: int = 1) -> JobRequisition:
        """Increment filled headcount and mark FILLED when headcount is exhausted."""
        if count < 1:
            raise ValidationError("Hire count must be >= 1")
        req = self.get(req_id)
        if req.status not in {JobStatus.APPROVED, JobStatus.PUBLISHED}:
            raise WorkflowTransitionError("Hires can only be recorded against APPROVED or PUBLISHED requisitions")
        if req.filled_count + count > req.headcount:
            raise ValidationError("Hire count exceeds remaining requisition headcount")
        req.filled_count += count
        if req.filled_count == req.headcount:
            req.status = JobStatus.FILLED
        req.bump_version()
        req.touch()
        return req

    def department_summary(self, department: str) -> DepartmentHeadcountSummary:
        """Compute headcount and budget summary for a department."""
        matching = [
            r for r in self._requisitions.values() if r.department.lower() == department.strip().lower()
        ]
        approved = sum(
            r.headcount
            for r in matching
            if r.status in {JobStatus.APPROVED, JobStatus.PUBLISHED, JobStatus.FILLED}
        )
        filled = sum(r.filled_count for r in matching)
        budget = sum((r.budget_max or r.budget_min or 0) * r.headcount for r in matching)
        return DepartmentHeadcountSummary(
            department=department,
            total_requisitions=len(matching),
            approved_headcount=approved,
            filled_headcount=filled,
            remaining_headcount=max(0, approved - filled),
            total_max_budget=budget,
        )
