"""Unit tests for HiringForecastService."""

from __future__ import annotations

from smarthire_enterprise.services.analytics.forecasting import HiringForecastService


def test_hiring_capacity_and_linear_trend() -> None:
    svc = HiringForecastService()
    fc = svc.forecast_capacity(
        target_hires=5,
        app_to_screen_rate=0.25,
        screen_to_interview_rate=0.50,
        interview_to_hire_rate=0.20,
    )
    assert fc.required_applicants == 200
    assert fc.required_screens == 50
    assert fc.required_interviews == 75
    assert fc.estimated_interviewer_hours == 75.0

    proj = svc.project_linear_trend([4, 6, 8, 10], periods_ahead=2)
    assert proj == [12.0, 14.0]
