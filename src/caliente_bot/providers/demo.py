"""Proveedor offline con datos de ejemplo (para usar sin claves de API)."""

from __future__ import annotations

from datetime import date, datetime, time

from ..models import Match, Odds, TeamForm
from .base import DataProvider


def _team(
    name: str,
    scored: float,
    conceded: float,
    results: str,
    yellows: float = 2.0,
    reds: float = 0.1,
) -> TeamForm:
    return TeamForm(
        name=name,
        goals_scored_avg=scored,
        goals_conceded_avg=conceded,
        recent_results=tuple(results),
        yellow_cards_avg=yellows,
        red_cards_avg=reds,
    )


class DemoProvider(DataProvider):
    """Genera una cartelera fija de partidos con cuotas realistas.

    Sirve para probar el bot de inmediato sin depender de ninguna API. Los
    números están inspirados en equipos reales pero son ilustrativos.
    """

    name = "demo"

    def fetch_matches(self, day: date) -> list[Match]:
        ko = datetime.combine(day, time(hour=19, minute=0))
        return [
            Match(
                match_id="demo-1",
                sport="futbol",
                league="Liga MX",
                home=_team("America", 2.1, 0.9, "WWWDW", yellows=1.8),
                away=_team("Queretaro", 0.8, 1.9, "LLDLL", yellows=2.6, reds=0.3),
                kickoff=ko,
                odds=Odds(home=1.45, draw=4.30, away=7.00),
                h2h=(6, 2, 1),
            ),
            Match(
                match_id="demo-2",
                sport="futbol",
                league="Liga MX",
                home=_team("Tigres", 1.6, 1.0, "WDWWL", yellows=2.9, reds=0.2),
                away=_team("Monterrey", 1.7, 1.1, "WWDLW", yellows=2.7, reds=0.2),
                kickoff=ko,
                odds=Odds(home=2.40, draw=3.30, away=2.90),
                h2h=(3, 3, 4),
            ),
            Match(
                match_id="demo-3",
                sport="futbol",
                league="Premier League",
                home=_team("Manchester City", 2.4, 0.8, "WWWWD", yellows=1.4),
                away=_team("Burnley", 0.9, 2.2, "LLLDL", yellows=2.1),
                kickoff=ko,
                odds=Odds(home=1.20, draw=6.50, away=13.0),
                h2h=(5, 1, 0),
            ),
            Match(
                match_id="demo-4",
                sport="futbol",
                league="La Liga",
                home=_team("Getafe", 1.0, 1.1, "DDLWD", yellows=3.2, reds=0.4),
                away=_team("Real Madrid", 2.3, 0.9, "WWWWW", yellows=1.6),
                kickoff=ko,
                odds=Odds(home=6.00, draw=3.90, away=1.55),
                h2h=(0, 2, 6),
            ),
        ]
