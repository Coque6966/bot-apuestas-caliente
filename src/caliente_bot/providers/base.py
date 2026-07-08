"""Interfaz de proveedores de datos (eventos + cuotas)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from ..models import Match


class DataProvider(ABC):
    """Fuente de partidos del día con sus cuotas."""

    name: str = "provider"

    @abstractmethod
    def fetch_matches(self, day: date) -> list[Match]:
        """Devuelve los partidos programados para ``day``."""
