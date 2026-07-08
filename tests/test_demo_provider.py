from datetime import date

from caliente_bot.config import Settings
from caliente_bot.models import Outcome
from caliente_bot.providers import get_provider
from caliente_bot.providers.demo import DemoProvider


def test_demo_provider_returns_matches():
    matches = DemoProvider().fetch_matches(date(2026, 1, 1))
    assert len(matches) == 4
    for m in matches:
        probs = m.odds.implied_probabilities()
        assert abs(sum(probs.values()) - 1.0) < 1e-9
        assert set(probs) == {Outcome.HOME, Outcome.DRAW, Outcome.AWAY}


def test_get_provider_demo_default():
    provider = get_provider("demo", Settings())
    assert provider.name == "demo"


def test_get_provider_requires_key_for_odds_api():
    try:
        get_provider("the-odds-api", Settings(the_odds_api_key=None))
    except ValueError as exc:
        assert "THE_ODDS_API_KEY" in str(exc)
    else:
        raise AssertionError("debe fallar sin API key")
