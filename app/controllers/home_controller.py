"""Homepage blueprint."""

from __future__ import annotations

from datetime import datetime

from babel.dates import format_datetime
from flask import Blueprint, render_template

from app.services.sales_dashboard_service import SalesDashboardService
from app.services.user_service import UserService

home_bp = Blueprint("home", __name__)
user_service = UserService()
sales_dashboard_service = SalesDashboardService()


@home_bp.route("/")
def index():
    """Displays a simple dashboard landing page."""

    stats = user_service.statistics()
    sales_dashboard = sales_dashboard_service.dashboard()
    localized_now = format_datetime(
        datetime.utcnow(),
        locale="fr",
    )
    return render_template(
        "home/index.html",
        stats=stats,
        localized_now=localized_now,
        sales_dashboard=sales_dashboard,
    )
