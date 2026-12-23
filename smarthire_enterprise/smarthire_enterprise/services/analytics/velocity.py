"""Hiring velocity analytics: time-to-hire, time-to-fill, and stage dwell percentiles."""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import timezone

from smarthire_enterprise.models.ats import JobApplication
from smarthire_enterprise.models.enums import ApplicationStage
from smarthire_enterprise.models.job import JobPosting


@dataclass(frozen=True, slots=True)
class StageDurationStats:
    """Dwell time statistics (in hours) for a pipeline stage."""

    stage: ApplicationStage
    sample_size: int
    mean_hours: float
    p50_hours: float
    p90_hours: float


@dataclass(frozen=True, slots=True)
class VelocityReport:
    """End-to-end hiring speed metrics."""

    hired_count: int
    time_to_hire_days_mean: float
    time_to_hire_days_p50: float
    time_to_hire_days_p90: float
    time_to_fill_days_mean: float
    stage_durations: tuple[StageDurationStats, ...]


class HiringVelocityService:
    """Calculates time-to-hire, time-to-fill, and P50/P90 stage dwell times."""

    @staticmethod
    def _ensure_utc(dt):
        return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt

    @staticmethod
    def _percentile(sorted_vals: list[float], pct: float) -> float:
        if not sorted_vals:
            return 0.0
        if len(sorted_vals) == 1:
            return round(sorted_vals[0], 2)
        idx = (len(sorted_vals) - 1) * (pct / 100.0)
        lo = math.floor(idx)
        hi = math.ceil(idx)
        if lo == hi:
            return round(sorted_vals[lo], 2)
        frac = idx - lo
        return round(sorted_vals[lo] * (1 - frac) + sorted_vals[hi] * frac, 2)

    def compute_velocity(
        self,
        applications: list[JobApplication],
        jobs_by_id: dict[str, JobPosting] | None = None,
    ) -> VelocityReport:
        """Compute time-to-hire, time-to-fill, and per-stage dwell percentiles."""
        tth_days: list[float] = []
        ttf_days: list[float] = []
        stage_hours: dict[ApplicationStage, list[float]] = {}

        for app in applications:
            if app.is_deleted:
                continue
            hist = sorted(app.stage_history, key=lambda h: self._ensure_utc(h.entered_at))
            for i in range(len(hist) - 1):
                dur_h = (
                    self._ensure_utc(hist[i + 1].entered_at) - self._ensure_utc(hist[i].entered_at)
                ).total_seconds() / 3600.0
                if dur_h >= 0:
                    stage_hours.setdefault(hist[i].to_stage, []).append(dur_h)

            if app.stage == ApplicationStage.HIRED and hist:
                applied_at = self._ensure_utc(hist[0].entered_at)
                hired_at = self._ensure_utc(hist[-1].entered_at)
                tth = max(0.0, (hired_at - applied_at).total_seconds() / 86400.0)
                tth_days.append(tth)

                if jobs_by_id and app.job_id in jobs_by_id:
                    job = jobs_by_id[app.job_id]
                    if job.published_at:
                        pub_at = self._ensure_utc(job.published_at)
                        ttf = max(0.0, (hired_at - pub_at).total_seconds() / 86400.0)
                        ttf_days.append(ttf)

        tth_sorted = sorted(tth_days)
        stage_stats = [
            StageDurationStats(
                stage=st,
                sample_size=len(vals),
                mean_hours=round(sum(vals) / len(vals), 2),
                p50_hours=self._percentile(sorted(vals), 50),
                p90_hours=self._percentile(sorted(vals), 90),
            )
            for st, vals in stage_hours.items()
        ]
        stage_stats.sort(key=lambda s: s.mean_hours, reverse=True)

        return VelocityReport(
            hired_count=len(tth_days),
            time_to_hire_days_mean=round(sum(tth_days) / len(tth_days), 2) if tth_days else 0.0,
            time_to_hire_days_p50=self._percentile(tth_sorted, 50),
            time_to_hire_days_p90=self._percentile(tth_sorted, 90),
            time_to_fill_days_mean=round(sum(ttf_days) / len(ttf_days), 2) if ttf_days else 0.0,
            stage_durations=tuple(stage_stats),
        )
