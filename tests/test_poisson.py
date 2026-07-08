from datetime import datetime

from caliente_bot.analysis.poisson import PoissonAnalyst
from caliente_bot.models import Match, Odds, Outcome, TeamForm


def _match(home_scored: float, away_scored: float) -> Match:
    return Match(
        match_id="t",
        sport="futbol",
        league="test",
        home=TeamForm("Local", home_scored, 1.0, ("W", "W")),
        away=TeamForm("Visita", away_scored, 1.0, ("L", "L")),
        kickoff=datetime(2026, 1, 1, 19, 0),
        odds=Odds(2.0, 3.0, 4.0),
    )


def test_probabilities_sum_to_one():
    op = PoissonAnalyst().analyze(_match(2.0, 1.0))
    assert abs(sum(op.probabilities.values()) - 1.0) < 1e-9


def test_stronger_home_team_more_likely_to_win():
    op = PoissonAnalyst().analyze(_match(3.0, 0.5))
    assert op.probabilities[Outcome.HOME] > op.probabilities[Outcome.AWAY]


def test_expected_goals_positive():
    hg, ag = PoissonAnalyst().expected_goals(_match(2.0, 1.5))
    assert hg > 0 and ag > 0
