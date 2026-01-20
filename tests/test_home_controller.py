from app.controllers import home_controller


def _stub_dashboard(ready: bool = False):
    summary = {
        "total_revenue": 10000,
        "pipeline_amount": 5000,
        "avg_ticket": 2000,
        "active_customers": 3,
        "win_rate": 60.0,
        "growth_pct": 20.0,
    }
    return {
        "ready": ready,
        "summary": summary,
        "monthly": [],
        "leaderboard": [{"rep_name": "Alice", "revenue_won": 7000, "conversion": 70.0, "deals_won": 2, "deals_lost": 1, "pipeline_count": 1}],
    }


def test_home_shows_alert_when_dashboard_missing(client, monkeypatch):
    monkeypatch.setattr(
        home_controller, "sales_dashboard_service", type("S", (), {"dashboard": lambda self=None: _stub_dashboard(ready=False)})()
    )

    response = client.get("/")

    assert response.status_code == 200
    assert b"Tableau de bord commercial" in response.data
    assert b"Dashboard ventes inactif" in response.data


def test_home_renders_kpis_when_ready(client, monkeypatch):
    monkeypatch.setattr(
        home_controller, "sales_dashboard_service", type("S", (), {"dashboard": lambda self=None: _stub_dashboard(ready=True)})()
    )

    response = client.get("/")

    assert response.status_code == 200
    assert b"Leaderboard" in response.data
    assert b"Alice" in response.data
    assert b"CA clos" in response.data
