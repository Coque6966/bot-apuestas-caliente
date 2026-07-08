"""Simulador Monte Carlo: cada simulación es un 'bot' que juega el partido."""

from __future__ import annotations

import random

from ..models import AnalystOpinion, Match, Outcome
from .base import Analyst
from .poisson import PoissonAnalyst


class MonteCarloAnalyst(Analyst):
    """Simula el partido muchas veces muestreando goles de una Poisson.

    Cada simulación es un "bot" independiente que juega el encuentro; el
    agregado de miles de simulaciones da una distribución de resultados
    robusta. El número de simulaciones es configurable.
    """

    name = "montecarlo"
    weight = 1.3

    def __init__(self, simulations: int = 1000, seed: int | None = 42) -> None:
        self.simulations = max(simulations, 1)
        self._rng = random.Random(seed)
        self._poisson = PoissonAnalyst()

    def analyze(self, match: Match) -> AnalystOpinion:
        home_xg, away_xg = self._poisson.expected_goals(match)
        home_w = draw = away_w = 0
        for _ in range(self.simulations):
            hg = self._poisson_sample(home_xg)
            ag = self._poisson_sample(away_xg)
            if hg > ag:
                home_w += 1
            elif hg == ag:
                draw += 1
            else:
                away_w += 1

        probs = {
            Outcome.HOME: home_w / self.simulations,
            Outcome.DRAW: draw / self.simulations,
            Outcome.AWAY: away_w / self.simulations,
        }
        return AnalystOpinion(analyst=self.name, probabilities=probs, weight=self.weight)

    def _poisson_sample(self, lmbda: float) -> int:
        """Muestreo de Poisson por el algoritmo de Knuth."""
        import math

        limit = math.exp(-lmbda)
        k = 0
        p = 1.0
        while True:
            k += 1
            p *= self._rng.random()
            if p <= limit:
                return k - 1
