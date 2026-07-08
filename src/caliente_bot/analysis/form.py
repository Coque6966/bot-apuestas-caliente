"""Analista basado en la forma reciente de cada equipo."""

from __future__ import annotations

from ..models import AnalystOpinion, Match
from .base import Analyst


class FormAnalyst(Analyst):
    """Usa los puntos de los últimos 5 partidos y una ventaja de localía.

    Convierte la forma reciente en una "fuerza" relativa y reparte la
    probabilidad de empate según lo parejo del enfrentamiento.
    """

    name = "forma"
    weight = 1.0

    def analyze(self, match: Match) -> AnalystOpinion:
        home_strength = match.home.points_last5 + 3.0  # bonus de localía
        away_strength = match.away.points_last5

        # Base para el empate: más alto cuanto más parejos estén.
        gap = abs(home_strength - away_strength)
        draw_strength = max(6.0 - gap, 2.0)

        probs = self._normalize(home_strength, draw_strength, away_strength)
        return AnalystOpinion(analyst=self.name, probabilities=probs, weight=self.weight)
