"""Configuración y umbrales del bot."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_dotenv(path: str | os.PathLike[str] = ".env") -> None:
    """Carga variables de un archivo .env al entorno (sin dependencias externas).

    No sobreescribe variables ya presentes en el entorno.
    """
    env_path = Path(path)
    if not env_path.is_file():
        return
    for line in env_path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


@dataclass(frozen=True)
class Settings:
    """Parámetros ajustables del motor de análisis.

    - ``min_confidence``: confianza mínima (0-1) para que un pick se muestre.
    - ``min_edge``: ventaja mínima del modelo sobre el mercado para considerarlo value bet.
    - ``simulations``: número de simulaciones Monte Carlo por partido (los "bots").
    - ``the_odds_api_key`` / ``football_data_key``: claves opcionales de APIs gratuitas.
    """

    min_confidence: float = 0.65
    min_edge: float = 0.03
    simulations: int = 1000
    max_picks: int = 10
    the_odds_api_key: str | None = None
    football_data_key: str | None = None

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()

        def _float(name: str, default: float) -> float:
            raw = os.environ.get(name)
            return float(raw) if raw else default

        def _int(name: str, default: int) -> int:
            raw = os.environ.get(name)
            return int(raw) if raw else default

        return cls(
            min_confidence=_float("BOT_MIN_CONFIDENCE", 0.65),
            min_edge=_float("BOT_MIN_EDGE", 0.03),
            simulations=_int("BOT_SIMULATIONS", 1000),
            max_picks=_int("BOT_MAX_PICKS", 10),
            the_odds_api_key=os.environ.get("THE_ODDS_API_KEY"),
            football_data_key=os.environ.get("FOOTBALL_DATA_API_KEY"),
        )
