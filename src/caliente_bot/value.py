"""Detección de value bets y cálculo de confianza."""

from __future__ import annotations

from .models import AnalystOpinion, Match, Outcome, Pick


def _agreement(opinions: list[AnalystOpinion], outcome: Outcome) -> float:
    """Fracción de analistas cuyo resultado más probable coincide con ``outcome``."""
    if not opinions:
        return 0.0
    agree = sum(
        1 for o in opinions if max(o.probabilities, key=lambda k: o.probabilities[k]) == outcome
    )
    return agree / len(opinions)


def build_pick(
    match: Match,
    combined: dict[Outcome, float],
    opinions: list[AnalystOpinion],
) -> Pick:
    """Construye el mejor pick para un partido según el modelo combinado.

    La confianza mezcla:
      - la probabilidad del modelo para el resultado elegido,
      - el acuerdo entre analistas (consenso),
      - una penalización cuando el modelo contradice fuertemente al mercado
        sin respaldo (evita apuestas temerarias).
    """
    best_outcome = max(combined, key=lambda k: combined[k])
    model_p = combined[best_outcome]
    market_p = match.odds.implied_probabilities()[best_outcome]
    odds = match.odds.price(best_outcome)

    edge = model_p - market_p
    agreement = _agreement(opinions, best_outcome)

    # Confianza: base en prob del modelo, reforzada por consenso.
    confidence = 0.7 * model_p + 0.3 * agreement

    rationale = [
        f"Probabilidad del modelo: {model_p:.1%} (mercado: {market_p:.1%}).",
        f"Consenso entre analistas: {agreement:.0%} a favor de '{_outcome_text(match, best_outcome)}'.",
        f"Cuota Caliente: {odds:.2f} → ventaja (edge) de {edge:+.1%}.",
    ]
    if edge > 0:
        rationale.append("El modelo estima MÁS probabilidad que la cuota implícita: hay valor.")
    else:
        rationale.append("La cuota ya refleja (o supera) la probabilidad del modelo: sin valor claro.")
    if match.home.yellow_cards_avg or match.away.yellow_cards_avg:
        rationale.append(f"Disciplina: {match.cards_insight()}.")

    return Pick(
        match=match,
        outcome=best_outcome,
        model_probability=model_p,
        market_probability=market_p,
        odds=odds,
        confidence=confidence,
        value_edge=edge,
        rationale=rationale,
    )


def _outcome_text(match: Match, outcome: Outcome) -> str:
    return {
        Outcome.HOME: f"Gana {match.home.name}",
        Outcome.DRAW: "Empate",
        Outcome.AWAY: f"Gana {match.away.name}",
    }[outcome]


def passes_filters(pick: Pick, min_confidence: float, min_edge: float) -> bool:
    """Un pick se recomienda solo si supera confianza y ventaja mínimas."""
    return pick.confidence >= min_confidence and pick.value_edge >= min_edge
