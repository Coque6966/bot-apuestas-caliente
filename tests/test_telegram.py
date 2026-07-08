from datetime import date, datetime

import pytest

from caliente_bot.models import Match, Odds, Outcome, Pick, TeamForm
from caliente_bot.notifiers.telegram import TelegramNotifier, format_picks_message


def _pick() -> Pick:
    match = Match(
        match_id="t",
        sport="futbol",
        league="Liga MX",
        home=TeamForm("America", 2.0, 1.0, ("W",), yellow_cards_avg=1.8),
        away=TeamForm("Queretaro", 1.0, 1.9, ("L",), yellow_cards_avg=2.6),
        kickoff=datetime(2026, 1, 1, 19, 0),
        odds=Odds(1.45, 4.3, 7.0),
    )
    return Pick(
        match=match,
        outcome=Outcome.HOME,
        model_probability=0.70,
        market_probability=0.648,
        odds=1.45,
        confidence=0.79,
        value_edge=0.052,
    )


def test_format_message_contains_pick_and_disclaimer():
    msg = format_picks_message([_pick()], date(2026, 1, 1), total_matches=4)
    assert "America vs Queretaro" in msg
    assert "1.45" in msg
    assert "Analicé <b>4</b> partidos" in msg
    assert "responsabilidad" in msg


def test_format_message_empty_picks():
    msg = format_picks_message([], date(2026, 1, 1), total_matches=3)
    assert "no hay apuestas con valor" in msg.lower()


def test_notifier_requires_credentials(monkeypatch):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.delenv("TELEGRAM_CHAT_ID", raising=False)
    with pytest.raises(ValueError):
        TelegramNotifier()
