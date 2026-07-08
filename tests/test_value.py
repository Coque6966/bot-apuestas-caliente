from datetime import datetime

from caliente_bot.models import AnalystOpinion, Match, Odds, Outcome, TeamForm
from caliente_bot.value import build_pick, passes_filters


def _match(odds: Odds) -> Match:
    return Match(
        match_id="t",
        sport="futbol",
        league="test",
        home=TeamForm("Local", 2.0, 1.0, ("W",)),
        away=TeamForm("Visita", 1.0, 1.5, ("L",)),
        kickoff=datetime(2026, 1, 1, 19, 0),
        odds=odds,
    )


def test_edge_positive_when_model_beats_market():
    match = _match(Odds(2.0, 3.5, 4.0))
    combined = {Outcome.HOME: 0.70, Outcome.DRAW: 0.20, Outcome.AWAY: 0.10}
    opinions = [AnalystOpinion("a", combined)]
    pick = build_pick(match, combined, opinions)
    assert pick.outcome == Outcome.HOME
    assert pick.value_edge > 0
    assert pick.expected_value > 0


def test_filter_rejects_low_confidence():
    match = _match(Odds(2.0, 3.5, 4.0))
    combined = {Outcome.HOME: 0.40, Outcome.DRAW: 0.33, Outcome.AWAY: 0.27}
    opinions = [AnalystOpinion("a", combined)]
    pick = build_pick(match, combined, opinions)
    assert not passes_filters(pick, min_confidence=0.65, min_edge=0.03)


def test_filter_rejects_no_edge():
    # Cuota implícita alta -> sin ventaja aunque prob del modelo sea alta.
    match = _match(Odds(1.10, 8.0, 20.0))
    combined = {Outcome.HOME: 0.80, Outcome.DRAW: 0.15, Outcome.AWAY: 0.05}
    opinions = [AnalystOpinion("a", combined)]
    pick = build_pick(match, combined, opinions)
    assert pick.value_edge < 0.03
    assert not passes_filters(pick, min_confidence=0.65, min_edge=0.03)
