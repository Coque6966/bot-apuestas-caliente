"""Proveedores de datos del bot."""

from ..config import Settings
from .base import DataProvider
from .demo import DemoProvider
from .the_odds_api import TheOddsApiProvider

__all__ = ["DataProvider", "DemoProvider", "TheOddsApiProvider", "get_provider"]


def get_provider(name: str, settings: Settings) -> DataProvider:
    """Selecciona un proveedor por nombre.

    - ``demo``: datos offline de ejemplo (por defecto, sin claves).
    - ``the-odds-api``: eventos y cuotas reales (requiere THE_ODDS_API_KEY).
    """
    name = name.lower()
    if name == "demo":
        return DemoProvider()
    if name in ("the-odds-api", "theoddsapi", "odds"):
        if not settings.the_odds_api_key:
            raise ValueError(
                "Falta THE_ODDS_API_KEY. Consíguela gratis en https://the-odds-api.com "
                "o usa --provider demo."
            )
        return TheOddsApiProvider(settings.the_odds_api_key)
    raise ValueError(f"Proveedor desconocido: {name!r}. Usa 'demo' o 'the-odds-api'.")
