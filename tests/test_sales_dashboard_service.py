import pytest

from app.repositories import DashboardDataUnavailable
from app.services.sales_dashboard_service import SalesDashboardService
from app.extensions import cache


class _FakeRepo:
    def summary(self):
        return {
            "total_revenue": 120000,
            "pipeline_amount": 45000,
            "avg_ticket": 20000,
            "active_customers": 12,
            "decided_deals": 5,
            "won_deals": 3,
        }

    def monthly_view(self):
        return [
            {
                "month_label": "2024-01",
                "revenue_won": 10000,
                "pipeline_amount": 8000,
                "deals_won": 1,
                "deals_lost": 1,
                "deals_total": 2,
                "customers_count": 2,
            },
            {
                "month_label": "2024-02",
                "revenue_won": 15000,
                "pipeline_amount": 9000,
                "deals_won": 2,
                "deals_lost": 0,
                "deals_total": 2,
                "customers_count": 2,
            },
        ]

    def leaderboard(self):
        return [
            {
                "rep_name": "Alice",
                "revenue_won": 70000,
                "deals_won": 3,
                "deals_lost": 1,
                "pipeline_count": 2,
            },
            {
                "rep_name": "Bruno",
                "revenue_won": 20000,
                "deals_won": 1,
                "deals_lost": 1,
                "pipeline_count": 1,
            },
        ]


class _FailingRepo:
    def summary(self):
        raise DashboardDataUnavailable("missing view")

    def monthly_view(self):
        raise DashboardDataUnavailable("missing view")

    def leaderboard(self):
        raise DashboardDataUnavailable("missing view")


@pytest.fixture(autouse=True)
def _clear_cache(app):
    cache.clear()
    yield
    cache.clear()


def test_dashboard_happy_path(app):
    service = SalesDashboardService(repository=_FakeRepo())

    payload = service.dashboard()

    assert payload["ready"] is True
    assert payload["monthly"][0]["month_label"] == "2024-01"
    assert payload["monthly"][1]["revenue_won"] == 15000

    summary = payload["summary"]
    assert summary["total_revenue"] == 120000
    assert summary["pipeline_amount"] == 45000
    assert summary["avg_ticket"] == 20000
    assert summary["active_customers"] == 12
    assert summary["win_rate"] == 60.0  # 3 won / 5 decided
    assert summary["growth_pct"] == 50.0  # (15k - 10k) / 10k

    leaderboard = payload["leaderboard"]
    assert leaderboard[0]["rep_name"] == "Alice"
    assert leaderboard[0]["conversion"] == 75.0  # 3/(3+1)
    assert leaderboard[1]["conversion"] == 50.0


def test_dashboard_handles_missing_view(app):
    service = SalesDashboardService(repository=_FailingRepo())

    payload = service.dashboard()

    assert payload["ready"] is False
    assert payload["summary"]["total_revenue"] == 0.0
    assert payload["monthly"] == []
    assert payload["leaderboard"] == []
