from datetime import date

from caliente_bot.config import Settings
from caliente_bot.engine import BettingBrain
from caliente_bot.providers.demo import DemoProvider
from caliente_bot.web import build_rows, create_app, render_dashboard


def _brain() -> BettingBrain:
    return BettingBrain(DemoProvider(), Settings(simulations=200))


def test_build_rows_marks_recommended_and_sorts_first():
    rows = build_rows(_brain(), date(2026, 1, 1))
    assert len(rows) == 4
    assert any(r.recommended for r in rows)
    # Los recomendados van primero.
    rec_flags = [r.recommended for r in rows]
    assert rec_flags == sorted(rec_flags, reverse=True)


def test_render_dashboard_has_green_class_for_recommended():
    rows = build_rows(_brain(), date(2026, 1, 1))
    html = render_dashboard(rows, date(2026, 1, 1))
    assert "card rec" in html  # tarjeta verde
    assert "Enviar picks a Telegram" in html
    assert "RECOMENDADO" in html


def test_app_index_returns_200():
    app = create_app(Settings(simulations=100), provider_name="demo")
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"Bot de Apuestas" in resp.data
