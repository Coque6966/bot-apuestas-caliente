"""Proveedor usando The Odds API (tiene capa gratuita: 500 req/mes)."""

from __future__ import annotations

from datetime import date, datetime, timezone

from ..models import Match, Odds, TeamForm
from .base import DataProvider

BASE_URL = "https://api.the-odds-api.com/v4"

# Deportes de fútbol soccer comunes; se pueden ampliar.
DEFAULT_SPORTS = [
    "soccer_mexico_ligamx",
    "soccer_epl",
    "soccer_spain_la_liga",
]


class TheOddsApiProvider(DataProvider):
    """Trae eventos y cuotas 1X2 reales desde The Odds API.

    The Odds API entrega cuotas pero no estadísticas detalladas de equipos,
    así que la forma de cada equipo se estima a partir de las cuotas del
    mercado (un estimador razonable para empezar sin otra fuente). Si más
    adelante añades una API de estadísticas, basta con enriquecer ``_team``.
    """

    name = "the_odds_api"

    def __init__(self, api_key: str, sports: list[str] | None = None) -> None:
        if not api_key:
            raise ValueError("Se requiere THE_ODDS_API_KEY para este proveedor")
        self.api_key = api_key
        self.sports = sports or DEFAULT_SPORTS

    def fetch_matches(self, day: date) -> list[Match]:
        import requests

        matches: list[Match] = []
        for sport in self.sports:
            resp = requests.get(
                f"{BASE_URL}/sports/{sport}/odds",
                params={
                    "apiKey": self.api_key,
                    "regions": "us,eu",
                    "markets": "h2h",
                    "oddsFormat": "decimal",
                },
                timeout=20,
            )
            if resp.status_code != 200:
                continue
            for event in resp.json():
                match = self._parse_event(sport, event, day)
                if match is not None:
                    matches.append(match)
        return matches

    def _parse_event(self, sport: str, event: dict, day: date) -> Match | None:
        try:
            kickoff = datetime.fromisoformat(event["commence_time"].replace("Z", "+00:00"))
        except (KeyError, ValueError):
            return None
        if kickoff.astimezone(timezone.utc).date() != day:
            return None

        home_name = event.get("home_team")
        away_name = event.get("away_team")
        if not home_name or not away_name:
            return None

        odds = self._best_odds(event, home_name, away_name)
        if odds is None:
            return None

        implied = odds.implied_probabilities()
        return Match(
            match_id=event.get("id", f"{home_name}-{away_name}"),
            sport="futbol",
            league=sport,
            home=self._team(home_name, implied_win=implied),
            away=self._team(away_name, implied_win=implied, away=True),
            kickoff=kickoff,
            odds=odds,
        )

    @staticmethod
    def _best_odds(event: dict, home_name: str, away_name: str) -> Odds | None:
        """Toma las mejores cuotas disponibles entre las casas del evento."""
        best = {"home": 0.0, "draw": 0.0, "away": 0.0}
        for book in event.get("bookmakers", []):
            for market in book.get("markets", []):
                if market.get("key") != "h2h":
                    continue
                for outcome in market.get("outcomes", []):
                    price = float(outcome.get("price", 0) or 0)
                    name = outcome.get("name")
                    if name == home_name:
                        best["home"] = max(best["home"], price)
                    elif name == away_name:
                        best["away"] = max(best["away"], price)
                    else:  # empate
                        best["draw"] = max(best["draw"], price)
        if best["home"] <= 1 or best["away"] <= 1 or best["draw"] <= 1:
            return None
        return Odds(home=best["home"], draw=best["draw"], away=best["away"], bookmaker="mejor_disponible")

    @staticmethod
    def _team(name: str, implied_win: dict, away: bool = False) -> TeamForm:
        # Estimación simple de goles a partir de la fuerza implícita del mercado.
        from ..models import Outcome

        strength = implied_win[Outcome.AWAY] if away else implied_win[Outcome.HOME]
        scored = round(0.8 + 2.2 * strength, 2)
        conceded = round(0.8 + 2.2 * (1 - strength), 2)
        return TeamForm(name=name, goals_scored_avg=scored, goals_conceded_avg=conceded, recent_results=())
