"""Interfaz de línea de comandos del bot."""

from __future__ import annotations

import argparse
from datetime import date, datetime

from .config import Settings
from .engine import BettingBrain
from .models import Pick
from .providers import get_provider

DISCLAIMER = (
    "AVISO: ninguna herramienta puede garantizar apuestas ganadoras. Esto es un "
    "análisis probabilístico para decisiones informadas, no una certeza. Apuesta "
    "con responsabilidad y solo lo que puedas permitirte perder."
)


def _parse_day(value: str | None) -> date:
    if not value:
        return date.today()
    return datetime.strptime(value, "%Y-%m-%d").date()


def _format_pick(index: int, pick: Pick) -> str:
    lines = [
        f"\n#{index} {pick.match.label}  [{pick.match.league}]",
        f"   Recomendación: {pick.outcome_text()}  @ cuota {pick.odds:.2f}",
        f"   Confianza: {pick.confidence:.0%}  |  Prob. modelo: {pick.model_probability:.0%}"
        f"  |  Ventaja: {pick.value_edge:+.1%}  |  VE: {pick.expected_value:+.2f}",
        "   Razones:",
    ]
    lines.extend(f"     - {r}" for r in pick.rationale)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="caliente-bot",
        description="Analiza los eventos del día y sugiere los picks de mayor confianza.",
    )
    parser.add_argument("--provider", default="demo", help="Fuente de datos: demo | the-odds-api")
    parser.add_argument("--date", dest="day", default=None, help="Fecha YYYY-MM-DD (por defecto hoy)")
    parser.add_argument("--min-confidence", type=float, default=None, help="Confianza mínima 0-1")
    parser.add_argument("--min-edge", type=float, default=None, help="Ventaja mínima 0-1")
    parser.add_argument("--simulations", type=int, default=None, help="Simulaciones Monte Carlo")
    parser.add_argument("--all", action="store_true", help="Muestra todos los partidos, no solo recomendados")
    parser.add_argument("--telegram", action="store_true", help="Envía los picks recomendados a Telegram")
    return parser


def _settings_from_args(args: argparse.Namespace) -> Settings:
    base = Settings.from_env()
    return Settings(
        min_confidence=args.min_confidence if args.min_confidence is not None else base.min_confidence,
        min_edge=args.min_edge if args.min_edge is not None else base.min_edge,
        simulations=args.simulations if args.simulations is not None else base.simulations,
        max_picks=base.max_picks,
        the_odds_api_key=base.the_odds_api_key,
        football_data_key=base.football_data_key,
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    settings = _settings_from_args(args)
    day = _parse_day(args.day)

    try:
        provider = get_provider(args.provider, settings)
    except ValueError as exc:
        print(f"Error: {exc}")
        return 2

    brain = BettingBrain(provider, settings)

    print("=" * 70)
    print(f"BOT DE APUESTAS CALIENTE — Análisis del {day.isoformat()}")
    print(f"Proveedor: {provider.name} | Simulaciones/partido: {settings.simulations}")
    print("=" * 70)

    if args.all:
        picks = brain.analyze_all(day)
        header = f"Todos los partidos analizados ({len(picks)}):"
    else:
        picks = brain.daily_picks(day)
        header = (
            f"Picks de alta confianza "
            f"(confianza ≥ {settings.min_confidence:.0%}, ventaja ≥ {settings.min_edge:.0%}): "
            f"{len(picks)}"
        )

    print(f"\n{header}")
    if not picks:
        print("\nNo hay picks que superen los umbrales hoy. Mejor no forzar apuestas.")
    for i, pick in enumerate(picks, start=1):
        print(_format_pick(i, pick))

    print("\n" + "-" * 70)
    print(DISCLAIMER)

    if args.telegram:
        _send_telegram(brain, day)
    return 0


def _send_telegram(brain: BettingBrain, day: date) -> None:
    from .notifiers import TelegramNotifier

    recommended = brain.daily_picks(day)
    total = len(brain.provider.fetch_matches(day))
    try:
        TelegramNotifier().send_picks(recommended, day, total_matches=total)
        print(f"\n📲 Telegram: enviados {len(recommended)} picks.")
    except (ValueError, RuntimeError) as exc:
        print(f"\n📲 Telegram: no se pudo enviar ({exc}).")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
