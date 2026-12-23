"""Timezone-aware interview scheduling, panel slot intersection, and conflict detection."""

from __future__ import annotations

from datetime import datetime, timedelta

from smarthire_enterprise.core.exceptions import ConflictError, NotFoundError, ValidationError
from smarthire_enterprise.models.enums import InterviewMode, InterviewStatus
from smarthire_enterprise.models.interview import AvailabilitySlot, InterviewSession


class InterviewSchedulerService:
    """Schedules single and panel interviews with multi-party availability intersection."""

    def __init__(self) -> None:
        self._sessions: dict[str, InterviewSession] = {}

    @staticmethod
    def _intersect_two_lists(
        list_a: list[tuple[datetime, datetime]],
        list_b: list[tuple[datetime, datetime]],
    ) -> list[tuple[datetime, datetime]]:
        result: list[tuple[datetime, datetime]] = []
        for s1, e1 in list_a:
            for s2, e2 in list_b:
                start = max(s1, s2)
                end = min(e1, e2)
                if end > start:
                    result.append((start, end))
        return sorted(result)

    def find_common_slots(
        self,
        candidate_slots: list[AvailabilitySlot],
        interviewer_slot_lists: list[list[AvailabilitySlot]],
        *,
        duration_minutes: int = 45,
        step_minutes: int = 15,
    ) -> list[tuple[datetime, datetime]]:
        """Find candidate-length UTC windows where candidate and all panel interviewers are free."""
        if duration_minutes <= 0:
            raise ValidationError("duration_minutes must be positive")
        if not candidate_slots or not interviewer_slot_lists:
            return []

        common: list[tuple[datetime, datetime]] = [
            (s.start_utc, s.end_utc) for s in candidate_slots
        ]
        for iv_slots in interviewer_slot_lists:
            common = self._intersect_two_lists(
                common,
                [(s.start_utc, s.end_utc) for s in iv_slots],
            )
            if not common:
                return []

        delta = timedelta(minutes=duration_minutes)
        step = timedelta(minutes=step_minutes)
        windows: list[tuple[datetime, datetime]] = []
        for win_start, win_end in common:
            cursor = win_start
            while cursor + delta <= win_end:
                windows.append((cursor, cursor + delta))
                cursor += step
        return windows

    def has_conflict(
        self,
        participant_id: str,
        start_utc: datetime,
        end_utc: datetime,
        *,
        ignore_session_id: str | None = None,
    ) -> bool:
        """Return True if participant has an active overlapping interview."""
        for sess in self._sessions.values():
            if sess.id == ignore_session_id:
                continue
            if sess.status in {InterviewStatus.CANCELLED, InterviewStatus.NO_SHOW}:
                continue
            participants = {sess.candidate_id, *sess.interviewer_ids}
            if sess.shadow_interviewer_id:
                participants.add(sess.shadow_interviewer_id)
            if participant_id not in participants:
                continue
            if start_utc < sess.scheduled_end_utc and sess.scheduled_start_utc < end_utc:
                return True
        return False

    def schedule_interview(
        self,
        *,
        application_id: str,
        job_id: str,
        candidate_id: str,
        interviewer_ids: list[str],
        start_utc: datetime,
        end_utc: datetime,
        mode: InterviewMode = InterviewMode.VIDEO,
        title: str = "Technical Interview",
        meeting_link: str = "",
        shadow_interviewer_id: str | None = None,
        rubric_id: str | None = None,
        tenant_id: str = "default",
    ) -> InterviewSession:
        """Schedule a new interview after verifying zero participant conflicts."""
        if not interviewer_ids:
            raise ValidationError("At least one interviewer_id is required")
        all_participants = [candidate_id, *interviewer_ids]
        if shadow_interviewer_id:
            all_participants.append(shadow_interviewer_id)

        for pid in all_participants:
            if self.has_conflict(pid, start_utc, end_utc):
                raise ConflictError(f"Participant {pid} has a scheduling conflict")

        session = InterviewSession(
            application_id=application_id,
            job_id=job_id,
            candidate_id=candidate_id,
            interviewer_ids=interviewer_ids,
            shadow_interviewer_id=shadow_interviewer_id,
            mode=mode,
            status=InterviewStatus.SCHEDULED,
            title=title,
            scheduled_start_utc=start_utc,
            scheduled_end_utc=end_utc,
            meeting_link=meeting_link,
            rubric_id=rubric_id,
            tenant_id=tenant_id,
        )
        self._sessions[session.id] = session
        return session

    def get_session(self, session_id: str) -> InterviewSession:
        if session_id not in self._sessions:
            raise NotFoundError(f"InterviewSession {session_id} not found")
        return self._sessions[session_id]

    def reschedule_interview(
        self,
        session_id: str,
        new_start_utc: datetime,
        new_end_utc: datetime,
    ) -> InterviewSession:
        """Reschedule an existing interview with conflict re-verification."""
        sess = self.get_session(session_id)
        for pid in [sess.candidate_id, *sess.interviewer_ids]:
            if self.has_conflict(pid, new_start_utc, new_end_utc, ignore_session_id=sess.id):
                raise ConflictError(f"Participant {pid} has a conflict at new time")
        sess.scheduled_start_utc = new_start_utc
        sess.scheduled_end_utc = new_end_utc
        sess.status = InterviewStatus.RESCHEDULED
        sess.bump_version()
        sess.touch()
        return sess

    def cancel_interview(self, session_id: str, reason: str = "") -> InterviewSession:
        """Cancel an interview session."""
        sess = self.get_session(session_id)
        sess.status = InterviewStatus.CANCELLED
        if reason:
            sess.notes = f"{sess.notes}\nCancelled: {reason}".strip()
        sess.bump_version()
        sess.touch()
        return sess
