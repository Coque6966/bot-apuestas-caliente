# Bot de Apuestas Caliente

Motor de análisis para apuestas deportivas (fútbol) enfocado en **Caliente**.
Revisa los eventos del día, analiza cada partido con varios modelos y te
entrega **solo los picks de mayor confianza y con valor** (value bets), con su
razonamiento.

> ⚠️ **Aviso importante y honesto:** ninguna herramienta —ni este bot, ni 1000
> bots, ni 100 IAs— puede *garantizar* que una apuesta va a acertar. Las
> apuestas deportivas son probabilísticas. Este proyecto te da un análisis
> serio para tomar mejores decisiones, **no certezas**. Apuesta con
> responsabilidad y solo lo que puedas permitirte perder.

## ¿Qué hace?

1. **Trae la cartelera del día** desde un proveedor de datos.
2. **Analiza cada partido** con un conjunto de "analistas" (el ensemble):
   - `poisson`: goles esperados con distribución de Poisson.
   - `montecarlo`: simula el partido N veces (cada simulación es un "bot").
   - `forma`: rendimiento reciente de cada equipo.
   - `h2h`: historial de enfrentamientos directos.
   - `mercado`: probabilidad implícita de las cuotas (de-vig).
3. **Combina las opiniones** en una probabilidad única y estable (ensemble
   ponderado).
4. **Detecta value bets**: compara la probabilidad del modelo contra la cuota
   de Caliente y calcula la ventaja (edge) y el valor esperado.
5. **Filtra por confianza**: solo muestra los picks que superan tus umbrales.

## Arquitectura

```
providers/  -> de dónde salen eventos + cuotas (demo, The Odds API)
analysis/   -> los modelos/analistas + el ensemble ("las IAs")
value.py    -> value bet + confianza
engine.py   -> el "cerebro" que orquesta todo
notifiers/  -> envío a Telegram
web.py      -> dashboard web (todos los partidos, recomendados en verde)
cli.py      -> línea de comandos
```

## Instalación

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Uso

Funciona **sin claves** usando datos de ejemplo (`demo`):

```bash
caliente-bot --provider demo
```

Con datos reales (The Odds API tiene capa gratuita de 500 req/mes):

```bash
export THE_ODDS_API_KEY=tu_clave   # https://the-odds-api.com
caliente-bot --provider the-odds-api --date 2026-07-08
```

Opciones útiles:

```bash
caliente-bot --min-confidence 0.7 --min-edge 0.05   # más estricto
caliente-bot --simulations 5000                     # más simulaciones
caliente-bot --all                                  # ver todos los partidos
caliente-bot --telegram                             # envía los picks a Telegram
```

### Telegram

Crea un bot con [@BotFather](https://t.me/BotFather), consigue tu `chat_id` con
[@userinfobot](https://t.me/userinfobot) y ponlos en `.env`:

```bash
TELEGRAM_BOT_TOKEN=123456:ABC...
TELEGRAM_CHAT_ID=987654321
caliente-bot --provider demo --telegram
```

### Dashboard web

Muestra **todos** los partidos del día; los recomendados por valor aparecen en
**verde**. Incluye botón para enviar los picks a Telegram.

```bash
caliente-bot-dashboard --provider demo        # abre en http://127.0.0.1:5000
```

## Configuración

Variables de entorno (ver `.env.example`):

| Variable | Descripción | Default |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | Token del bot de Telegram | — |
| `TELEGRAM_CHAT_ID` | Chat destino de los picks | — |
| `THE_ODDS_API_KEY` | Clave de The Odds API | — |
| `BOT_MIN_CONFIDENCE` | Confianza mínima (0-1) | 0.65 |
| `BOT_MIN_EDGE` | Ventaja mínima sobre el mercado (0-1) | 0.03 |
| `BOT_SIMULATIONS` | Simulaciones Monte Carlo por partido | 1000 |
| `BOT_MAX_PICKS` | Máximo de picks a mostrar | 10 |

## Desarrollo

```bash
ruff check .
mypy
pytest
```

## Roadmap / mejoras posibles

- Añadir una API de estadísticas real (API-Football) para forma, lesiones y H2H.
- Mercados adicionales (over/under, hándicap, ambos anotan).
- Backtesting histórico para calibrar pesos del ensemble.
- Gestión de bankroll (criterio de Kelly).
- Scraping oficial de cuotas de Caliente (revisar sus términos de uso antes).
