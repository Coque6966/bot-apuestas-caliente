"""Interfaz común de los analistas (cada uno actúa como una 'IA' del ensemble)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..models import AnalystOpinion, Match


class Analyst(ABC):
    """Un analista produce probabilidades 1X2 a partir de un partido."""

    name: str = "analyst"
    weight: float = 1.0

    @abstractmethod
    def analyze(self, match: Match) -> AnalystOpinion:
        """Devuelve la opinión probabilística del analista para el partido."""

    @staticmethod
    def _normalize(home: float, draw: float, away: float) -> dict:
        from ..models import Outcome

        total = home + draw + away
        if total <= 0:
            return {Outcome.HOME: 1 / 3, Outcome.DRAW: 1 / 3, Outcome.AWAY: 1 / 3}
        return {
            Outcome.HOME: home / total,
            Outcome.DRAW: draw / total,
            Outcome.AWAY: away / total,
        }
