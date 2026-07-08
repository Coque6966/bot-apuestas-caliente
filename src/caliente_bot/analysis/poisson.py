"""Analista basado en el modelo de Poisson para goles esperados."""

from __future__ import annotations

import math

from ..models import AnalystOpinion, Match
from .base import Analyst

# Ventaja de localía típica en fútbol (multiplicador sobre goles esperados).
HOME_ADVANTAGE = 1.15
MAX_GOALS = 8


def _poisson_pmf(lmbda: float, k: int) -> float:
    return math.exp(-lmbda) * lmbda**k / math.factorial(k)


class PoissonAnalyst(Analyst):
    """Estima el marcador con distribuciones de Poisson independientes.

    Los goles esperados de cada equipo se derivan del ataque propio y la
    defensa rival, ajustados por localía. Luego se suma la probabilidad de
    cada marcador posible para obtener 1X2.
    """

    name = "poisson"
    weight = 1.4

    def _expected_goals(self, match: Match) -> tuple[float, float]:
        home = match.home
        away = match.away
        home_xg = (home.goals_scored_avg + away.goals_conceded_avg) / 2 * HOME_ADVANTAGE
        away_xg = (away.goals_scored_avg + home.goals_conceded_avg) / 2
        return max(home_xg, 0.1), max(away_xg, 0.1)

    def analyze(self, match: Match) -> AnalystOpinion:
        home_xg, away_xg = self._expected_goals(match)

        p_home = p_draw = p_away = 0.0
        for hg in range(MAX_GOALS + 1):
            for ag in range(MAX_GOALS + 1):
                p = _poisson_pmf(home_xg, hg) * _poisson_pmf(away_xg, ag)
                if hg > ag:
                    p_home += p
                elif hg == ag:
                    p_draw += p
                else:
                    p_away += p

        probs = self._normalize(p_home, p_draw, p_away)
        return AnalystOpinion(analyst=self.name, probabilities=probs, weight=self.weight)

    def expected_goals(self, match: Match) -> tuple[float, float]:
        """Expone los goles esperados para el simulador Monte Carlo."""
        return self._expected_goals(match)
