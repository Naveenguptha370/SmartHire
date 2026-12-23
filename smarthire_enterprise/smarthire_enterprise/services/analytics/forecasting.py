"""Hiring capacity planning, funnel reverse-forecasting, and linear trend projection."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class HiringCapacityForecast:
    """Resource and pipeline volume forecast to hit a target hire count."""

    target_hires: int
    required_applicants: int
    required_screens: int
    required_interviews: int
    estimated_interviewer_hours: float
    estimated_weeks_to_fill: float


class HiringForecastService:
    """Forecasts pipeline volume, interviewer capacity, and hiring trends."""

    def forecast_capacity(
        self,
        *,
        target_hires: int,
        app_to_screen_rate: float = 0.25,
        screen_to_interview_rate: float = 0.50,
        interview_to_hire_rate: float = 0.20,
        avg_interviews_per_candidate: float = 3.0,
        hours_per_interview: float = 1.0,
        avg_time_to_hire_days: float = 28.0,
        weekly_applicant_inflow: float = 40.0,
    ) -> HiringCapacityForecast:
        """Reverse-calculate required pipeline volume and interviewer hours for target hires."""
        if target_hires <= 0:
            return HiringCapacityForecast(0, 0, 0, 0, 0.0, 0.0)

        req_interview_candidates = math.ceil(target_hires / max(0.01, interview_to_hire_rate))
        req_screens = math.ceil(req_interview_candidates / max(0.01, screen_to_interview_rate))
        req_applicants = math.ceil(req_screens / max(0.01, app_to_screen_rate))
        total_interviews = math.ceil(req_interview_candidates * avg_interviews_per_candidate)
        iv_hours = round(total_interviews * hours_per_interview, 2)

        inflow_weeks = req_applicants / max(1.0, weekly_applicant_inflow)
        est_weeks = round(max(avg_time_to_hire_days / 7.0, inflow_weeks), 2)

        return HiringCapacityForecast(
            target_hires=target_hires,
            required_applicants=req_applicants,
            required_screens=req_screens,
            required_interviews=total_interviews,
            estimated_interviewer_hours=iv_hours,
            estimated_weeks_to_fill=est_weeks,
        )

    @staticmethod
    def project_linear_trend(historical_monthly_hires: list[int], periods_ahead: int = 3) -> list[float]:
        """Project future monthly hires using ordinary least squares linear regression."""
        n = len(historical_monthly_hires)
        if n == 0 or periods_ahead <= 0:
            return []
        if n == 1:
            return [float(historical_monthly_hires[0])] * periods_ahead

        xs = list(range(n))
        mean_x = sum(xs) / n
        mean_y = sum(historical_monthly_hires) / n
        num = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, historical_monthly_hires))
        den = sum((x - mean_x) ** 2 for x in xs)
        slope = (num / den) if den > 0 else 0.0
        intercept = mean_y - slope * mean_x

        return [round(max(0.0, intercept + slope * (n + i)), 2) for i in range(periods_ahead)]
