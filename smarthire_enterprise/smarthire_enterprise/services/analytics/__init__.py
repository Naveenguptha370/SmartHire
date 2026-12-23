"""Recruitment analytics, funnel metrics, velocity, sourcing, EEO, forecasting, and reports."""

from smarthire_enterprise.services.analytics.diversity_eeo import (
    CohortSelectionRate,
    EEOAnalyticsService,
    EEOParityReport,
)
from smarthire_enterprise.services.analytics.executive_summary import (
    ExecutiveAnalyticsService,
    ExecutiveKPISnapshot,
)
from smarthire_enterprise.services.analytics.forecasting import (
    HiringCapacityForecast,
    HiringForecastService,
)
from smarthire_enterprise.services.analytics.funnel import (
    FunnelAnalyticsService,
    FunnelReport,
    StageFunnelMetric,
)
from smarthire_enterprise.services.analytics.recruiter_metrics import (
    RecruiterMetricsService,
    RecruiterProductivityReport,
)
from smarthire_enterprise.services.analytics.report_builder import ReportBuilderService
from smarthire_enterprise.services.analytics.sourcing import (
    ChannelAttribution,
    SourcingAnalyticsService,
)
from smarthire_enterprise.services.analytics.velocity import (
    HiringVelocityService,
    StageDurationStats,
    VelocityReport,
)

__all__ = [
    "FunnelAnalyticsService",
    "FunnelReport",
    "StageFunnelMetric",
    "HiringVelocityService",
    "StageDurationStats",
    "VelocityReport",
    "ChannelAttribution",
    "SourcingAnalyticsService",
    "RecruiterMetricsService",
    "RecruiterProductivityReport",
    "CohortSelectionRate",
    "EEOAnalyticsService",
    "EEOParityReport",
    "HiringCapacityForecast",
    "HiringForecastService",
    "ReportBuilderService",
    "ExecutiveAnalyticsService",
    "ExecutiveKPISnapshot",
]
