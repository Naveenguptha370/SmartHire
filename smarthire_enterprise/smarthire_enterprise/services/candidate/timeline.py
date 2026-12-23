"""Career timeline analysis, overlap-safe experience calculation, and gap detection."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from smarthire_enterprise.core.types import DateRange
from smarthire_enterprise.models.candidate import CandidateProfile, EducationRecord, WorkExperience


@dataclass(frozen=True, slots=True)
class TimelineGap:
    """Represents a gap between consecutive employment periods."""

    start_date: date
    end_date: date
    duration_months: int
    is_significant: bool


@dataclass(frozen=True, slots=True)
class CareerProgression:
    """Aggregated career timeline metrics for a candidate."""

    total_experience_months: int
    total_experience_years: float
    unique_companies: int
    total_roles: int
    average_tenure_months: float
    longest_tenure_months: int
    shortest_tenure_months: int
    inferred_seniority: str
    job_hopping_flag: bool
    gaps: list[TimelineGap]
    overlapping_periods: int


class CandidateTimelineService:
    """Analyzes candidate work and education timelines without double-counting overlaps."""

    SENIORITY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("EXECUTIVE", ("cto", "vp", "vice president", "chief", "head of", "director")),
        ("STAFF_PRINCIPAL", ("principal", "staff", "distinguished", "architect", "fellow")),
        ("SENIOR_LEAD", ("senior", "sr.", "sr ", "lead", "tech lead", "manager")),
        ("MID", ("engineer ii", "developer ii", "mid", "specialist", "analyst", "consultant")),
        ("JUNIOR", ("junior", "jr.", "jr ", "associate", "intern", "trainee", "entry")),
    )

    def _merge_intervals(self, ranges: list[DateRange], reference: date) -> list[DateRange]:
        """Merge overlapping or adjacent DateRange intervals."""
        if not ranges:
            return []
        sorted_ranges = sorted(ranges, key=lambda r: r.start)
        merged: list[DateRange] = [sorted_ranges[0]]
        for current in sorted_ranges[1:]:
            prev = merged[-1]
            prev_end = prev.end or reference
            curr_end = current.end or reference
            if current.start <= prev_end:
                new_end = max(prev_end, curr_end)
                merged[-1] = DateRange(
                    start=prev.start,
                    end=None if (prev.end is None or current.end is None) else new_end,
                )
            else:
                merged.append(current)
        return merged

    def calculate_total_experience(
        self,
        experiences: list[WorkExperience],
        *,
        deduplicate_overlaps: bool = True,
        reference_date: date | None = None,
    ) -> tuple[int, float]:
        """Return (total_months, total_years) across work experiences."""
        if not experiences:
            return 0, 0.0
        ref = reference_date or date.today()
        ranges = [DateRange(start=exp.start_date, end=exp.end_date) for exp in experiences]
        if deduplicate_overlaps:
            ranges = self._merge_intervals(ranges, ref)
        total_months = sum(r.months_between(ref) for r in ranges)
        return total_months, round(total_months / 12.0, 2)

    def count_overlaps(
        self,
        experiences: list[WorkExperience],
        reference_date: date | None = None,
    ) -> int:
        """Count pairs of overlapping employment intervals."""
        ref = reference_date or date.today()
        ranges = [DateRange(start=e.start_date, end=e.end_date) for e in experiences]
        overlaps = 0
        for i in range(len(ranges)):
            for j in range(i + 1, len(ranges)):
                if ranges[i].overlaps(ranges[j], ref):
                    overlaps += 1
        return overlaps

    def detect_employment_gaps(
        self,
        experiences: list[WorkExperience],
        *,
        min_gap_months: int = 3,
        significant_threshold_months: int = 6,
        reference_date: date | None = None,
    ) -> list[TimelineGap]:
        """Identify gaps >= min_gap_months between merged employment intervals."""
        if len(experiences) < 2:
            return []
        ref = reference_date or date.today()
        merged = self._merge_intervals(
            [DateRange(start=e.start_date, end=e.end_date) for e in experiences],
            ref,
        )
        gaps: list[TimelineGap] = []
        for idx in range(len(merged) - 1):
            prev_end = merged[idx].end or ref
            next_start = merged[idx + 1].start
            if next_start > prev_end:
                months = DateRange(start=prev_end, end=next_start).months_between(ref)
                if months >= min_gap_months:
                    gaps.append(
                        TimelineGap(
                            start_date=prev_end,
                            end_date=next_start,
                            duration_months=months,
                            is_significant=months >= significant_threshold_months,
                        )
                    )
        return gaps

    def infer_seniority(self, experiences: list[WorkExperience], total_years: float) -> str:
        """Infer seniority level from most recent titles and total experience."""
        if not experiences:
            return "ENTRY"
        ordered = sorted(experiences, key=lambda e: e.start_date, reverse=True)
        latest_title = ordered[0].title.lower()
        for level, keywords in self.SENIORITY_KEYWORDS:
            if any(kw in latest_title for kw in keywords):
                return level
        if total_years >= 10:
            return "STAFF_PRINCIPAL"
        if total_years >= 5:
            return "SENIOR_LEAD"
        if total_years >= 2:
            return "MID"
        return "JUNIOR"

    def analyze_progression(
        self,
        profile: CandidateProfile,
        *,
        reference_date: date | None = None,
    ) -> CareerProgression:
        """Compute full career progression metrics for a candidate profile."""
        ref = reference_date or date.today()
        exps = profile.experiences
        if not exps:
            return CareerProgression(
                total_experience_months=0,
                total_experience_years=0.0,
                unique_companies=0,
                total_roles=0,
                average_tenure_months=0.0,
                longest_tenure_months=0,
                shortest_tenure_months=0,
                inferred_seniority="ENTRY",
                job_hopping_flag=False,
                gaps=[],
                overlapping_periods=0,
            )

        total_months, total_years = self.calculate_total_experience(
            exps, deduplicate_overlaps=True, reference_date=ref
        )
        tenures = [
            max(1, DateRange(start=e.start_date, end=e.end_date).months_between(ref))
            for e in exps
        ]
        avg_tenure = round(sum(tenures) / len(tenures), 2)
        unique_companies = len({e.company.strip().lower() for e in exps})
        short_stints = sum(1 for t in tenures if t < 12)
        job_hopping = len(exps) >= 3 and (short_stints / len(exps)) >= 0.6 and avg_tenure < 14.0

        return CareerProgression(
            total_experience_months=total_months,
            total_experience_years=total_years,
            unique_companies=unique_companies,
            total_roles=len(exps),
            average_tenure_months=avg_tenure,
            longest_tenure_months=max(tenures),
            shortest_tenure_months=min(tenures),
            inferred_seniority=self.infer_seniority(exps, total_years),
            job_hopping_flag=job_hopping,
            gaps=self.detect_employment_gaps(exps, reference_date=ref),
            overlapping_periods=self.count_overlaps(exps, reference_date=ref),
        )

    def validate_timeline_consistency(
        self,
        experiences: list[WorkExperience],
        education: list[EducationRecord],
    ) -> list[str]:
        """Return non-fatal timeline consistency warnings for recruiter review."""
        warnings: list[str] = []
        current_roles = [e for e in experiences if e.is_current]
        if len(current_roles) > 2:
            warnings.append(f"Candidate lists {len(current_roles)} concurrent current positions.")
        for edu in education:
            if edu.end_year and edu.end_year > date.today().year + 6:
                warnings.append(f"Education end year {edu.end_year} at {edu.institution} is unusually far in the future.")
        return warnings
