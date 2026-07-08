"""Analista basado en el historial directo (head to head)."""

from __future__ import annotations

from ..models import AnalystOpinion, Match, Outcome
from .base import Analyst


class HeadToHeadAnalyst(Analyst):
    """Reparte probabilidad según los enfrentamientos históricos recientes.

    Aplica suavizado de Laplace para no dar 0% a resultados sin muestras.
    """

    name = "h2h"
    weight = 0.7

    def analyze(self, match: Match) -> AnalystOpinion:
        home_w, draws, away_w = match.h2h
        # Suavizado: +1 a cada resultado.
        probs = self._normalize(home_w + 1, draws + 1, away_w + 1)
        _ = Outcome  # asegura import usado para claridad de tipos
        return AnalystOpinion(analyst=self.name, probabilities=probs, weight=self.weight)
