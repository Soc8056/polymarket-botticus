# Polymarket BTC Trading Bot

AI-powered trading bot for Polymarket Bitcoin Up/Down prediction markets.

**Core thesis:** Find divergences between objective probability (data-driven) and crowd probability (market price driven by psychology), then trade the gap.

## Quick Start

### Prerequisites
- Python 3.11+
- [uv](https://github.com/astral-sh/uv) (fast Python package manager)
- A funded Polymarket wallet (see Setup Guide below)

### 1. Clone & Install

```bash
git clone <your-repo-url>
cd polymarket-bot
uv sync
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your actual API keys (see Setup Guide)
```

### 3. Verify Setup

```bash
uv run python scripts/verify_setup.py
```

### 4. Run the Bot (Paper Mode)

```bash
uv run python -m src.main --mode paper
```

---

## Setup Guide

### Accounts Needed

| Service | URL | What You Need |
|---------|-----|---------------|
| Polymarket | https://polymarket.com | Account + funded wallet |
| Anthropic | https://console.anthropic.com | API key |
| Binance | https://binance.com | API key + secret |
| FRED | https://fred.stlouisfed.org/docs/api/api_key.html | API key |

### Wallet Setup (CRITICAL — read carefully)

1. Create a **dedicated** MetaMask wallet (DO NOT use your personal wallet)
2. Fund it with USDC on Polygon network ($50-100 to start)
3. Fund it with a small amount of POL for gas (~$5)
4. Log into Polymarket with this wallet and **make one manual trade** (any market, any amount). This activates API trading permissions.
5. Run `uv run python scripts/derive_api_keys.py` to generate your CLOB API credentials
6. Add all credentials to your `.env` file

### Railway Deployment

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login & deploy
railway login
railway init
railway up
```

---

## Project Structure

```
polymarket-bot/
├── src/
│   ├── main.py              # Entry point — run modes: live, paper, backtest
│   ├── config.py             # Configuration loader
│   ├── data/                 # Phase 1: Data pipeline
│   │   ├── polymarket.py     # Market discovery, prices, order books
│   │   ├── btc_price.py      # BTC candles, technical indicators
│   │   ├── macro.py          # FRED data, fear/greed index
│   │   ├── whales.py         # Top trader tracking
│   │   └── websocket.py      # Real-time Polymarket streams
│   ├── signals/              # Phase 2: Signal engine
│   │   ├── quantitative.py   # Objective probability model
│   │   ├── qualitative.py    # Claude LLM analysis layer
│   │   ├── divergence.py     # Core divergence detector
│   │   └── whale_confirm.py  # Whale confirmation filter
│   ├── execution/            # Phase 4: Trading
│   │   ├── trader.py         # Order placement & management
│   │   ├── risk.py           # Risk management rules
│   │   ├── positions.py      # Position tracking
│   │   └── paper_trader.py   # Paper trading simulator
│   ├── analysis/             # Phase 5: Self-learning
│   │   ├── journal.py        # Trade logging
│   │   ├── post_trade.py     # Automated analysis
│   │   └── recalibrate.py    # Threshold adjustment
│   └── utils/
│       ├── db.py             # Database connection & models
│       ├── logger.py         # Logging config
│       └── alerts.py         # Telegram/Discord notifications
├── tests/                    # Test suite
├── scripts/                  # Setup & utility scripts
│   ├── verify_setup.py       # Verify all APIs and connections
│   ├── derive_api_keys.py    # Generate Polymarket CLOB credentials
│   └── seed_historical.py    # Backfill historical data
├── config/
│   └── risk_limits.yaml      # Risk management parameters
├── dashboards/               # Monitoring UI (Phase 4)
├── .env.example              # Environment variable template
├── pyproject.toml            # Python dependencies
├── railway.toml              # Railway deployment config
├── Dockerfile                # Container config
└── README.md
```

---

## Run Modes

```bash
# Paper trading (no real money, logs hypothetical trades)
uv run python -m src.main --mode paper

# Backtesting against historical data
uv run python -m src.main --mode backtest --days 30

# Live trading (REAL MONEY — requires explicit confirmation)
uv run python -m src.main --mode live

# Data collection only (just fills the database, no trading)
uv run python -m src.main --mode collect
```

---

## Risk Rules (Non-Negotiable)

These are hardcoded in `config/risk_limits.yaml` and enforced by `src/execution/risk.py`:

- Max position per trade: $5 (Phase 4 starting point)
- Max total exposure: $50
- Max daily loss: $20 → bot stops for the day
- Max consecutive losses: 5 → bot pauses and alerts
- No trading if BTC moved >3% in last hour
- No trading 2hr before / 1hr after FOMC, CPI releases
