# Contributing — Collaboration Workflow

## Branch Strategy

```
main          ← always stable, auto-deploys to Railway
├── red/*     ← Red's feature branches (data pipeline, execution, self-learning)
└── you/*     ← Your feature branches (signals, backtesting, risk)
```

### Rules
1. **Never push directly to `main`.** Always use a PR.
2. **Both partners approve PRs that touch risk_limits.yaml.** No exceptions.
3. **One person can approve PRs for their own modules** (e.g., Red approves his own data pipeline PR after you've had a chance to look).
4. **Signal engine changes (src/signals/) need both approvals** — this is the shared brain.

## Workflow

```bash
# Start a new feature
git checkout main
git pull
git checkout -b red/polymarket-data     # or you/quant-model

# Work on it
# ... code, test, commit ...

# Push and open PR
git push -u origin red/polymarket-data
# Open PR on GitHub, tag your partner for review
```

## Module Ownership

| Module | Owner | Approver |
|--------|-------|----------|
| `src/data/*` | Red | Red (you review) |
| `src/signals/quantitative.py` | You | You (Red reviews) |
| `src/signals/qualitative.py` | You | You (Red reviews) |
| `src/signals/divergence.py` | Both | Both must approve |
| `src/signals/whale_confirm.py` | Both | Both must approve |
| `src/execution/trader.py` | Red | Red (you review) |
| `src/execution/risk.py` | You | Both must approve |
| `src/execution/paper_trader.py` | Red | Red |
| `src/analysis/*` | Red | Red (you validate outputs) |
| `config/risk_limits.yaml` | Both | **Both must approve** |
| `src/main.py` | Both | Both |

## Environment Variables

- Never commit `.env` files
- Share API keys via encrypted DM (Signal, not regular text)
- The shared wallet private key lives ONLY in Railway env vars
- Both partners should have Railway dashboard access

## Testing

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src

# Run a specific test file
uv run pytest tests/test_signals.py
```

Write tests for:
- Signal engine edge cases (what happens at exactly the threshold?)
- Risk management (does the bot actually stop when limits are hit?)
- Data pipeline (does it handle API failures gracefully?)

## Commit Messages

Use prefixes:
- `data:` — Phase 1 data pipeline work
- `signal:` — Phase 2 signal engine work
- `backtest:` — Phase 3 backtesting
- `exec:` — Phase 4 execution engine
- `learn:` — Phase 5 self-learning
- `risk:` — Risk management changes
- `infra:` — Deployment, CI/CD, config
- `fix:` — Bug fixes
- `docs:` — Documentation

Example: `signal: add RSI feature to quantitative model`
