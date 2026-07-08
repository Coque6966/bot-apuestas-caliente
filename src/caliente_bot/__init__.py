"""Bot de análisis de apuestas deportivas para Caliente.

Un motor multi-agente que analiza los eventos del día, estima probabilidades
con varios modelos (Poisson, Monte Carlo, forma, head-to-head, mercado) y
recomienda solo los picks de mayor confianza y valor.
"""

from .config import Settings
from .engine import BettingBrain

__version__ = "0.1.0"
__all__ = ["BettingBrain", "Settings", "__version__"]
