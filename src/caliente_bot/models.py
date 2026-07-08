"""Modelos de datos centrales del bot de apuestas."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Outcome(str, Enum):
    """Resultado de un mercado 1X2 (local / empate / visitante)."""

    HOME = "home"
    DRAW = "draw"
    AWAY = "away"


@dataclass(frozen=True)
class TeamForm:
    """Forma reciente de un equipo (últimos partidos)."""

    name: str
    goals_scored_avg: float
    goals_conceded_avg: float
    # Resultados recientes como lista de 'W' (gana), 'D' (empata), 'L' (pierde).
    recent_results: tuple[str, ...] = field(default_factory=tuple)
    # Promedios disciplinarios por partido.
    yellow_cards_avg: float = 0.0
    red_cards_avg: float = 0.0

    @property
    def points_last5(self) -> int:
        pts = {"W": 3, "D": 1, "L": 0}
        return sum(pts.get(r, 0) for r in self.recent_results[-5:])


@dataclass(frozen=True)
class Odds:
    """Cuotas decimales de una casa de apuestas para el mercado 1X2."""

    home: float
    draw: float
    away: float
    bookmaker: str = "caliente"

    def implied_probabilities(self) -> dict[Outcome, float]:
        """Probabilidades implícitas normalizadas (sin margen de la casa / de-vig)."""
        raw = {
            Outcome.HOME: 1.0 / self.home,
            Outcome.DRAW: 1.0 / self.draw,
            Outcome.AWAY: 1.0 / self.away,
        }
        overround = sum(raw.values())
        return {k: v / overround for k, v in raw.items()}

    def price(self, outcome: Outcome) -> float:
        return {Outcome.HOME: self.home, Outcome.DRAW: self.draw, Outcome.AWAY: self.away}[outcome]


@dataclass(frozen=True)
class Match:
    """Un evento deportivo del día."""

    match_id: str
    sport: str
    league: str
    home: TeamForm
    away: TeamForm
    kickoff: datetime
    odds: Odds
    # Head to head: victorias históricas recientes (local, empate, visitante).
    h2h: tuple[int, int, int] = (0, 0, 0)

    @property
    def label(self) -> str:
        return f"{self.home.name} vs {self.away.name}"

    @property
    def expected_cards(self) -> float:
        """Tarjetas amarillas totales esperadas (suma de promedios de ambos equipos)."""
        return round(self.home.yellow_cards_avg + self.away.yellow_cards_avg, 1)

    def cards_insight(self) -> str:
        """Lectura rápida del mercado disciplinario del partido."""
        total = self.expected_cards
        if total >= 5.0:
            tag = "partido caliente: tendencia a MÁS de 4.5 tarjetas"
        elif total <= 3.0:
            tag = "partido tranquilo: tendencia a MENOS de 3.5 tarjetas"
        else:
            tag = "tarjetas en rango medio"
        return f"~{total} amarillas esperadas ({tag})"


@dataclass(frozen=True)
class AnalystOpinion:
    """Opinión probabilística de un analista individual (una 'IA' del ensemble)."""

    analyst: str
    probabilities: dict[Outcome, float]
    weight: float = 1.0


@dataclass
class Pick:
    """Recomendación final para un partido."""

    match: Match
    outcome: Outcome
    model_probability: float
    market_probability: float
    odds: float
    confidence: float
    value_edge: float
    rationale: list[str] = field(default_factory=list)

    @property
    def expected_value(self) -> float:
        """Valor esperado de apostar 1 unidad a esta selección."""
        return self.model_probability * self.odds - 1.0

    def outcome_text(self) -> str:
        return {
            Outcome.HOME: f"Gana {self.match.home.name}",
            Outcome.DRAW: "Empate",
            Outcome.AWAY: f"Gana {self.match.away.name}",
        }[self.outcome]
