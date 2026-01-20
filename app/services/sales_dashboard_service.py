"""Business layer for the sales dashboard."""

from __future__ import annotations

from typing import Any

from app.extensions import cache
from app.repositories import DashboardDataUnavailable, SalesDashboardRepository


class SalesDashboardService:
    """Fetches KPI data and prepares it for the home dashboard."""

    def __init__(self, repository: SalesDashboardRepository | None = None) -> None:
        self.repository = repository or SalesDashboardRepository()

    @cache.memoize(timeout=60)
    def dashboard(self) -> dict[str, Any]:
        """Return the full dashboard payload (cached for 60s)."""

        try:
            summary_row = self.repository.summary()
            monthly = self.repository.monthly_view()
            leaderboard = self.repository.leaderboard()
        except DashboardDataUnavailable:
            return self._empty()

        summary = self._compute_summary(summary_row, monthly)
        leaderboard = self._enrich_leaderboard(leaderboard)
        return {
            "ready": True,
            "summary": summary,
            "monthly": monthly,
            "leaderboard": leaderboard,
        }

    def _compute_summary(
        self, row: dict[str, Any] | None, monthly: list[dict[str, Any]]
    ) -> dict[str, Any]:
        if not row:
            return self._empty()["summary"]

        decisions = int(row.get("decided_deals") or 0)
        won_deals = int(row.get("won_deals") or 0)
        win_rate = round((won_deals / decisions) * 100, 1) if decisions else 0.0
        growth = self._compute_growth(monthly)

        return {
            "total_revenue": float(row.get("total_revenue") or 0),
            "pipeline_amount": float(row.get("pipeline_amount") or 0),
            "avg_ticket": float(row.get("avg_ticket") or 0),
            "active_customers": int(row.get("active_customers") or 0),
            "win_rate": win_rate,
            "growth_pct": growth,
        }

    def _compute_growth(self, monthly: list[dict[str, Any]]) -> float:
        """Month-over-month revenue growth based on the view."""

        if len(monthly) < 2:
            return 0.0
        latest = float(monthly[-1].get("revenue_won") or 0)
        previous = float(monthly[-2].get("revenue_won") or 0)
        if previous == 0:
            return 100.0 if latest > 0 else 0.0
        return round(((latest - previous) / previous) * 100, 1)

    def _enrich_leaderboard(self, rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        leaderboard: list[dict[str, Any]] = []
        for row in rows:
            won = int(row.get("deals_won") or 0)
            lost = int(row.get("deals_lost") or 0)
            denominator = won + lost
            conversion = round((won / denominator) * 100, 1) if denominator else 0.0
            leaderboard.append(
                {
                    "rep_name": row.get("rep_name"),
                    "revenue_won": float(row.get("revenue_won") or 0),
                    "deals_won": won,
                    "deals_lost": lost,
                    "pipeline_count": int(row.get("pipeline_count") or 0),
                    "conversion": conversion,
                }
            )
        return leaderboard

    def _empty(self) -> dict[str, Any]:
        return {
            "ready": False,
            "summary": {
                "total_revenue": 0.0,
                "pipeline_amount": 0.0,
                "avg_ticket": 0.0,
                "active_customers": 0,
                "win_rate": 0.0,
                "growth_pct": 0.0,
            },
            "monthly": [],
            "leaderboard": [],
        }
