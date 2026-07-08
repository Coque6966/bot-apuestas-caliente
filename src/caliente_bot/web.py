"""Dashboard web: muestra todos los partidos, los recomendados en verde."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from .config import Settings
from .engine import BettingBrain
from .models import Pick
from .providers import get_provider
from .value import passes_filters


@dataclass
class Row:
    pick: Pick
    recommended: bool


def build_rows(brain: BettingBrain, day: date) -> list[Row]:
    """Analiza todos los partidos y marca cuáles se recomiendan."""
    matches = brain.provider.fetch_matches(day)
    rows = [
        Row(
            pick=brain.analyze_match(m),
            recommended=False,
        )
        for m in matches
    ]
    for row in rows:
        row.recommended = passes_filters(
            row.pick, brain.settings.min_confidence, brain.settings.min_edge
        )
    # Recomendados primero, luego por confianza.
    rows.sort(key=lambda r: (r.recommended, r.pick.confidence), reverse=True)
    return rows


def _row_html(row: Row) -> str:
    p = row.pick
    cls = "card rec" if row.recommended else "card"
    badge = (
        '<span class="badge green">RECOMENDADO</span>'
        if row.recommended
        else '<span class="badge gray">sin valor</span>'
    )
    edge_cls = "pos" if p.value_edge >= 0 else "neg"
    return f"""
    <div class="{cls}">
      <div class="card-head">
        <div class="teams">{_esc(p.match.label)}</div>
        <div>{badge}</div>
      </div>
      <div class="league">{_esc(p.match.league)} · {p.match.kickoff.strftime('%H:%M')}</div>
      <div class="pick">✅ {_esc(p.outcome_text())} <span class="odds">@ {p.odds:.2f}</span></div>
      <div class="stats">
        <div class="stat"><span>Confianza</span><b>{p.confidence:.0%}</b></div>
        <div class="stat"><span>Prob. modelo</span><b>{p.model_probability:.0%}</b></div>
        <div class="stat"><span>Mercado</span><b>{p.market_probability:.0%}</b></div>
        <div class="stat"><span>Valor</span><b class="{edge_cls}">{p.value_edge:+.1%}</b></div>
      </div>
      <div class="conf-bar"><div class="conf-fill" style="width:{p.confidence*100:.0f}%"></div></div>
      <div class="cards">🟨 {_esc(p.match.cards_insight())}</div>
    </div>
    """


def render_dashboard(rows: list[Row], day: date, sent: str | None = None) -> str:
    recommended = sum(1 for r in rows if r.recommended)
    cards = "".join(_row_html(r) for r in rows)
    notice = f'<div class="toast">{_esc(sent)}</div>' if sent else ""
    return _PAGE.format(
        day=day.isoformat(),
        total=len(rows),
        recommended=recommended,
        cards=cards,
        notice=notice,
    )


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def create_app(settings: Settings | None = None, provider_name: str = "demo"):
    """Crea la app Flask del dashboard."""
    from flask import Flask, redirect, request, url_for

    settings = settings or Settings.from_env()
    app = Flask(__name__)

    def _brain() -> BettingBrain:
        return BettingBrain(get_provider(provider_name, settings), settings)

    @app.route("/")
    def index() -> str:
        day = date.today()
        rows = build_rows(_brain(), day)
        sent = request.args.get("sent")
        return render_dashboard(rows, day, sent)

    @app.route("/send-telegram", methods=["POST"])
    def send_telegram():
        from .notifiers import TelegramNotifier

        day = date.today()
        brain = _brain()
        rows = build_rows(brain, day)
        picks = [r.pick for r in rows if r.recommended]
        try:
            TelegramNotifier().send_picks(picks, day, total_matches=len(rows))
            msg = f"Enviados {len(picks)} picks a Telegram ✔"
        except (ValueError, RuntimeError) as exc:
            msg = f"No se pudo enviar a Telegram: {exc}"
        return redirect(url_for("index", sent=msg))

    return app


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="caliente-bot-dashboard")
    parser.add_argument("--provider", default="demo")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args(argv)

    app = create_app(provider_name=args.provider)
    app.run(host=args.host, port=args.port, debug=False)
    return 0


_PAGE = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bot de Apuestas Caliente</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, Segoe UI, Roboto, Helvetica, Arial, sans-serif;
    background: radial-gradient(1200px 600px at 50% -10%, #14304a 0%, #0b1220 55%, #070b13 100%);
    color: #e8eef7; min-height: 100vh; padding: 28px 16px 60px;
  }}
  .wrap {{ max-width: 1100px; margin: 0 auto; }}
  header {{ text-align: center; margin-bottom: 26px; }}
  h1 {{ font-size: 30px; letter-spacing: .5px; }}
  h1 .hot {{ color: #ff5c5c; }}
  .sub {{ color: #9fb1c9; margin-top: 6px; font-size: 15px; }}
  .summary {{
    display: flex; gap: 14px; justify-content: center; margin: 22px 0 10px; flex-wrap: wrap;
  }}
  .pill {{ background: #12203400; border: 1px solid #24384f; border-radius: 999px;
    padding: 8px 16px; font-size: 14px; color: #cfe0f4; }}
  .pill b {{ color: #fff; }}
  .send {{ text-align: center; margin: 18px 0 26px; }}
  .send button {{
    background: linear-gradient(180deg,#2ea6ff,#1b74d6); color: #fff; border: 0;
    padding: 12px 22px; border-radius: 12px; font-size: 15px; font-weight: 600;
    cursor: pointer; box-shadow: 0 6px 18px rgba(43,124,214,.35);
  }}
  .send button:hover {{ filter: brightness(1.07); }}
  .toast {{ background: #123a2a; border: 1px solid #1f7a53; color: #b9f5d6;
    padding: 10px 16px; border-radius: 10px; text-align: center; margin-bottom: 18px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(320px,1fr)); gap: 16px; }}
  .card {{
    background: #101a2b; border: 1px solid #22344a; border-radius: 16px; padding: 18px;
    transition: transform .12s ease, box-shadow .12s ease;
  }}
  .card:hover {{ transform: translateY(-2px); }}
  .card.rec {{
    border-color: #2fbf71; background: linear-gradient(180deg,#0f2a1e 0%, #101f2b 70%);
    box-shadow: 0 0 0 1px #2fbf71 inset, 0 8px 24px rgba(47,191,113,.18);
  }}
  .card-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .teams {{ font-size: 17px; font-weight: 700; }}
  .league {{ color: #8aa0bd; font-size: 13px; margin: 4px 0 12px; }}
  .badge {{ font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 999px; white-space: nowrap; }}
  .badge.green {{ background: #1f7a4d; color: #d6ffe9; }}
  .badge.gray {{ background: #2a3a4f; color: #9fb1c9; }}
  .pick {{ font-size: 16px; margin-bottom: 12px; }}
  .odds {{ color: #ffd166; font-weight: 700; }}
  .stats {{ display: grid; grid-template-columns: repeat(4,1fr); gap: 8px; margin-bottom: 12px; }}
  .stat {{ background: #0b1524; border: 1px solid #1d2d42; border-radius: 10px; padding: 8px 6px; text-align: center; }}
  .stat span {{ display: block; font-size: 10px; color: #7f95b3; text-transform: uppercase; letter-spacing: .4px; }}
  .stat b {{ font-size: 15px; }}
  .stat b.pos {{ color: #4ee39b; }}
  .stat b.neg {{ color: #ff7a7a; }}
  .conf-bar {{ height: 7px; background: #0b1524; border-radius: 999px; overflow: hidden; margin-bottom: 10px; }}
  .conf-fill {{ height: 100%; background: linear-gradient(90deg,#2ea6ff,#2fbf71); }}
  .cards {{ font-size: 13px; color: #cbd8ea; }}
  footer {{ text-align: center; color: #6f84a3; font-size: 12px; margin-top: 34px; line-height: 1.6; }}
</style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>🔥 Bot de Apuestas <span class="hot">Caliente</span></h1>
      <div class="sub">Análisis del {day} — multi-modelo (Poisson · Monte Carlo · forma · H2H · mercado · tarjetas)</div>
    </header>
    {notice}
    <div class="summary">
      <div class="pill">Partidos analizados: <b>{total}</b></div>
      <div class="pill">🟢 Recomendados: <b>{recommended}</b></div>
    </div>
    <div class="send">
      <form action="/send-telegram" method="post">
        <button type="submit">📲 Enviar picks a Telegram</button>
      </form>
    </div>
    <div class="grid">
      {cards}
    </div>
    <footer>
      Verde = apuesta recomendada por valor y confianza. El resto se muestra para tu referencia.<br>
      ⚠️ Ninguna apuesta está garantizada. Análisis probabilístico, no certezas. Juega con responsabilidad.
    </footer>
  </div>
</body>
</html>
"""


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
