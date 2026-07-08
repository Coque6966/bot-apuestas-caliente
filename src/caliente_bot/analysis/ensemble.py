"""Ensemble: combina las opiniones de todos los analistas ('las 100 IAs')."""

from __future__ import annotations

from ..models import AnalystOpinion, Match, Outcome
from .base import Analyst


class Ensemble:
    """Promedio ponderado de las probabilidades de varios analistas.

    Cada analista aporta una opinión 1X2 con un peso. El ensemble las
    combina en una única distribución de probabilidad más estable que la de
    cualquier modelo individual (reduce varianza y sesgos).
    """

    def __init__(self, analysts: list[Analyst]) -> None:
        if not analysts:
            raise ValueError("El ensemble necesita al menos un analista")
        self.analysts = analysts

    def opinions(self, match: Match) -> list[AnalystOpinion]:
        return [a.analyze(match) for a in self.analysts]

    def combine(self, match: Match) -> tuple[dict[Outcome, float], list[AnalystOpinion]]:
        opinions = self.opinions(match)
        total_weight = sum(o.weight for o in opinions)
        combined = {Outcome.HOME: 0.0, Outcome.DRAW: 0.0, Outcome.AWAY: 0.0}
        for op in opinions:
            for outcome, prob in op.probabilities.items():
                combined[outcome] += prob * op.weight
        combined = {k: v / total_weight for k, v in combined.items()}
        # Renormaliza por seguridad numérica.
        s = sum(combined.values())
        combined = {k: v / s for k, v in combined.items()}
        return combined, opinions
