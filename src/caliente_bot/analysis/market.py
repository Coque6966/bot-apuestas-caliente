"""Analista que incorpora la sabiduría del mercado (cuotas de la casa)."""

from __future__ import annotations

from ..models import AnalystOpinion, Match
from .base import Analyst


class MarketAnalyst(Analyst):
    """Usa las probabilidades implícitas del mercado sin margen (de-vig).

    El mercado suele ser un estimador fuerte, por eso tiene peso alto. El
    objetivo del bot NO es ignorarlo, sino encontrar dónde nuestros modelos
    difieren de él con fundamento (value bets).
    """

    name = "mercado"
    weight = 1.2

    def analyze(self, match: Match) -> AnalystOpinion:
        probs = match.odds.implied_probabilities()
        return AnalystOpinion(analyst=self.name, probabilities=probs, weight=self.weight)
