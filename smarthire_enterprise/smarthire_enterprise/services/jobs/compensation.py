"""Salary band normalization, multi-currency conversion, and market benchmarking."""

from __future__ import annotations

from dataclasses import dataclass

from smarthire_enterprise.core.exceptions import ValidationError
from smarthire_enterprise.models.job import JobPosting


@dataclass(frozen=True, slots=True)
class MarketBenchmark:
    """Market compensation percentiles (annual USD) and competitiveness verdict."""

    role_family: str
    seniority: str
    p25_usd: int
    p50_usd: int
    p75_usd: int
    p90_usd: int
    offered_midpoint_usd: int
    competitiveness: str
    percentile_estimate: int


class CompensationBenchmarkService:
    """Normalizes compensation across currencies/periods and benchmarks against market bands."""

    FX_TO_USD: dict[str, float] = {
        "USD": 1.0,
        "EUR": 1.08,
        "GBP": 1.27,
        "CAD": 0.73,
        "AUD": 0.65,
        "SGD": 0.74,
        "INR": 0.012,
    }

    # (p25, p50, p75, p90) in annual USD
    MARKET_BANDS: dict[tuple[str, str], tuple[int, int, int, int]] = {
        ("engineering", "junior"): (85000, 105000, 125000, 145000),
        ("engineering", "mid"): (115000, 140000, 165000, 190000),
        ("engineering", "senior"): (150000, 180000, 215000, 250000),
        ("engineering", "staff"): (195000, 235000, 280000, 330000),
        ("data_ai", "mid"): (120000, 145000, 175000, 205000),
        ("data_ai", "senior"): (155000, 190000, 230000, 270000),
        ("product", "senior"): (145000, 175000, 210000, 245000),
        ("design", "mid"): (100000, 122000, 145000, 168000),
    }

    def convert(self, amount: float, from_currency: str, to_currency: str = "USD") -> float:
        """Convert monetary amount using deterministic reference FX rates."""
        src = from_currency.strip().upper()
        dst = to_currency.strip().upper()
        if src not in self.FX_TO_USD or dst not in self.FX_TO_USD:
            raise ValidationError(f"Unsupported currency conversion: {src} -> {dst}")
        usd_amount = amount * self.FX_TO_USD[src]
        return round(usd_amount / self.FX_TO_USD[dst], 2)

    @staticmethod
    def normalize_to_annual(amount: float, period: str = "annual") -> float:
        """Normalize hourly, monthly, or annual compensation to annual equivalent."""
        p = period.strip().lower()
        if p == "annual":
            return round(amount, 2)
        if p == "monthly":
            return round(amount * 12.0, 2)
        if p == "hourly":
            return round(amount * 2080.0, 2)
        raise ValidationError(f"Unsupported pay period '{period}'")

    def benchmark_job(
        self,
        job: JobPosting,
        *,
        role_family: str = "engineering",
        seniority: str = "senior",
    ) -> MarketBenchmark:
        """Evaluate a JobPosting's salary band against market percentiles."""
        key = (role_family.strip().lower(), seniority.strip().lower())
        p25, p50, p75, p90 = self.MARKET_BANDS.get(key, (120000, 150000, 180000, 210000))

        low = job.salary_min or job.salary_max or p50
        high = job.salary_max or job.salary_min or p50
        midpoint_local = (low + high) / 2.0
        midpoint_usd = int(round(self.convert(midpoint_local, job.currency, "USD")))

        if midpoint_usd < p25:
            comp = "BELOW_MARKET"
            pct = max(5, int(25 * (midpoint_usd / max(1, p25))))
        elif midpoint_usd <= p75:
            comp = "COMPETITIVE"
            pct = 25 + int(50 * ((midpoint_usd - p25) / max(1, p75 - p25)))
        else:
            comp = "ABOVE_MARKET"
            pct = min(99, 75 + int(20 * ((midpoint_usd - p75) / max(1, p90 - p75))))

        return MarketBenchmark(
            role_family=role_family,
            seniority=seniority,
            p25_usd=p25,
            p50_usd=p50,
            p75_usd=p75,
            p90_usd=p90,
            offered_midpoint_usd=midpoint_usd,
            competitiveness=comp,
            percentile_estimate=pct,
        )
