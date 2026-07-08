"""Envío de picks a Telegram vía Bot API."""

from __future__ import annotations

import os
from datetime import date

from ..models import Pick

API_URL = "https://api.telegram.org/bot{token}/sendMessage"


def _esc(text: str) -> str:
    """Escapa caracteres reservados de HTML de Telegram."""
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def format_picks_message(picks: list[Pick], day: date, total_matches: int) -> str:
    """Arma el mensaje HTML para Telegram.

    Muestra los picks recomendados (con valor) y un resumen. Los partidos sin
    valor no se listan aquí en detalle para no saturar el chat.
    """
    header = (
        f"🎯 <b>Picks del día {day.isoformat()}</b>\n"
        f"Analicé <b>{total_matches}</b> partidos. "
        f"Recomendados por valor: <b>{len(picks)}</b>\n"
    )
    if not picks:
        return header + "\n🔴 Hoy no hay apuestas con valor claro. Mejor no forzar."

    lines = [header]
    for i, p in enumerate(picks, start=1):
        lines.append(
            f"\n🟢 <b>#{i} {_esc(p.match.label)}</b>  <i>({_esc(p.match.league)})</i>\n"
            f"   ✅ {_esc(p.outcome_text())}  @ <b>{p.odds:.2f}</b>\n"
            f"   Confianza: <b>{p.confidence:.0%}</b> · "
            f"Prob. modelo: {p.model_probability:.0%} · "
            f"Valor: <b>{p.value_edge:+.1%}</b>\n"
            f"   🟨 {_esc(p.match.cards_insight())}"
        )
    lines.append(
        "\n\n⚠️ <i>Ninguna apuesta está garantizada. Análisis probabilístico, "
        "no certezas. Juega con responsabilidad.</i>"
    )
    return "".join(lines)


class TelegramNotifier:
    """Cliente mínimo para mandar mensajes a un chat de Telegram."""

    def __init__(self, token: str | None = None, chat_id: str | None = None) -> None:
        self.token = token or os.environ.get("TELEGRAM_BOT_TOKEN")
        self.chat_id = chat_id or os.environ.get("TELEGRAM_CHAT_ID")
        if not self.token or not self.chat_id:
            raise ValueError(
                "Faltan TELEGRAM_BOT_TOKEN y/o TELEGRAM_CHAT_ID (ponlos en .env)."
            )

    def send(self, text: str) -> dict:
        """Envía un mensaje. Devuelve la respuesta JSON de la API."""
        import requests

        resp = requests.post(
            API_URL.format(token=self.token),
            json={
                "chat_id": self.chat_id,
                "text": text,
                "parse_mode": "HTML",
                "disable_web_page_preview": True,
            },
            timeout=20,
        )
        data = resp.json()
        if not data.get("ok"):
            raise RuntimeError(f"Telegram rechazó el mensaje: {data}")
        return data

    def send_picks(self, picks: list[Pick], day: date, total_matches: int) -> dict:
        return self.send(format_picks_message(picks, day, total_matches))
