"""Read-only access to sales tables and the dashboard view."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db


class DashboardDataUnavailable(RuntimeError):
    """Raised when the dashboard view or source tables are missing."""


class SalesDashboardRepository:
    """Encapsulates SQL needed by the sales dashboard."""

    def __init__(self) -> None:
        self.session = db.session

    def monthly_view(self) -> list[dict[str, Any]]:
        """Return aggregated KPIs per month from the Postgres view."""

        sql = text(
            """
            SELECT
                month_label,
                revenue_won,
                pipeline_amount,
                deals_won,
                deals_lost,
                deals_total,
                customers_count
            FROM v_sales_dashboard
            ORDER BY month_start;
            """
        )
        return self._fetch_all(sql)

    def summary(self) -> dict[str, Any]:
        """Return overall KPIs used by the cards."""

        sql = text(
            """
            SELECT
                COALESCE(SUM(CASE WHEN status = 'won' THEN amount END), 0) AS total_revenue,
                COALESCE(SUM(CASE WHEN status = 'pipeline' THEN amount END), 0) AS pipeline_amount,
                COALESCE(AVG(CASE WHEN status = 'won' THEN amount END), 0) AS avg_ticket,
                COUNT(DISTINCT CASE WHEN status IN ('won', 'pipeline') THEN customer_id END) AS active_customers,
                COUNT(*) FILTER (WHERE status IN ('won', 'lost')) AS decided_deals,
                COUNT(*) FILTER (WHERE status = 'won') AS won_deals
            FROM deals;
            """
        )
        return self._fetch_one(sql)

    def leaderboard(self, limit: int = 5) -> list[dict[str, Any]]:
        """Return top performers ordered by closed revenue."""

        sql = text(
            """
            SELECT
                sr.id,
                sr.first_name || ' ' || sr.last_name AS rep_name,
                COALESCE(SUM(CASE WHEN d.status = 'won' THEN d.amount END), 0) AS revenue_won,
                COUNT(*) FILTER (WHERE d.status = 'won') AS deals_won,
                COUNT(*) FILTER (WHERE d.status = 'lost') AS deals_lost,
                COUNT(*) FILTER (WHERE d.status = 'pipeline') AS pipeline_count
            FROM sales_reps sr
            LEFT JOIN deals d ON d.sales_rep_id = sr.id
            GROUP BY sr.id
            ORDER BY revenue_won DESC, rep_name
            LIMIT :limit;
            """
        )
        return self._fetch_all(sql, {"limit": limit})

    def _fetch_all(self, sql_stmt: Any, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        try:
            result = self.session.execute(sql_stmt, params or {})
        except SQLAlchemyError as exc:  # pragma: no cover - defensive fallback
            self.session.rollback()
            raise DashboardDataUnavailable from exc

        rows: list[dict[str, Any]] = []
        for row in result.mappings():
            rows.append({key: self._to_native(value) for key, value in row.items()})
        return rows

    def _fetch_one(self, sql_stmt: Any, params: dict[str, Any] | None = None) -> dict[str, Any]:
        rows = self._fetch_all(sql_stmt, params)
        return rows[0] if rows else {}

    @staticmethod
    def _to_native(value: Any) -> Any:
        if isinstance(value, Decimal):
            return float(value)
        return value
