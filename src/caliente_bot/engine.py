"""El 'cerebro': orquesta proveedores, analistas, ensemble y filtros."""

from __future__ import annotations

from datetime import date

from .analysis import (
    Ensemble,
    FormAnalyst,
    HeadToHeadAnalyst,
    MarketAnalyst,
    MonteCarloAnalyst,
    PoissonAnalyst,
)
from .config import Settings
from .models import Match, Pick
from .providers.base import DataProvider
from .value import build_pick, passes_filters


def default_ensemble(settings: Settings) -> Ensemble:
    """Construye el conjunto de analistas ('las IAs') del cerebro."""
    return Ensemble(
        [
            PoissonAnalyst(),
            MonteCarloAnalyst(simulations=settings.simulations),
            FormAnalyst(),
            HeadToHeadAnalyst(),
            MarketAnalyst(),
        ]
    )


class BettingBrain:
    """Analiza la cartelera del día y devuelve los picks de alta confianza."""

    def __init__(self, provider: DataProvider, settings: Settings) -> None:
        self.provider = provider
        self.settings = settings
        self.ensemble = default_ensemble(settings)

    def analyze_match(self, match: Match) -> Pick:
        combined, opinions = self.ensemble.combine(match)
        return build_pick(match, combined, opinions)

    def daily_picks(self, day: date) -> list[Pick]:
        """Devuelve los mejores picks del día ordenados por confianza."""
        matches = self.provider.fetch_matches(day)
        picks = [self.analyze_match(m) for m in matches]
        recommended = [
            p
            for p in picks
            if passes_filters(p, self.settings.min_confidence, self.settings.min_edge)
        ]
        recommended.sort(key=lambda p: (p.confidence, p.value_edge), reverse=True)
        return recommended[: self.settings.max_picks]

    def analyze_all(self, day: date) -> list[Pick]:
        """Analiza todos los partidos (sin filtrar), ordenados por confianza."""
        matches = self.provider.fetch_matches(day)
        picks = [self.analyze_match(m) for m in matches]
        picks.sort(key=lambda p: p.confidence, reverse=True)
        return picks
