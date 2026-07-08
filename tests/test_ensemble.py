from datetime import date

from caliente_bot.config import Settings
from caliente_bot.engine import BettingBrain, default_ensemble
from caliente_bot.providers.demo import DemoProvider


def test_ensemble_probabilities_normalized():
    settings = Settings(simulations=200)
    ensemble = default_ensemble(settings)
    match = DemoProvider().fetch_matches(date(2026, 1, 1))[0]
    combined, opinions = ensemble.combine(match)
    assert abs(sum(combined.values()) - 1.0) < 1e-9
    assert len(opinions) == 5


def test_brain_returns_sorted_high_confidence_picks():
    settings = Settings(min_confidence=0.6, min_edge=0.0, simulations=200)
    brain = BettingBrain(DemoProvider(), settings)
    picks = brain.daily_picks(date(2026, 1, 1))
    assert picks, "el demo debe producir al menos un pick de alta confianza"
    confidences = [p.confidence for p in picks]
    assert confidences == sorted(confidences, reverse=True)
    assert all(p.confidence >= 0.6 for p in picks)
