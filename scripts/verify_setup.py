"""
Phase 0 Verification Script
============================
Run this after filling in your .env file to confirm everything is connected.

Usage: uv run python scripts/verify_setup.py
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from rich.console import Console
from rich.table import Table

console = Console()


def check_env_var(name: str, secret: bool = True) -> tuple[bool, str]:
    """Check if an environment variable is set."""
    val = os.getenv(name, "")
    if not val:
        return False, "NOT SET"
    if secret:
        return True, f"{val[:4]}...{val[-4:]}" if len(val) > 8 else "****"
    return True, val


def check_polymarket_read() -> tuple[bool, str]:
    """Test read-only access to Polymarket Gamma API."""
    try:
        import httpx

        resp = httpx.get(
            "https://gamma-api.polymarket.com/markets",
            params={"active": "true", "closed": "false", "limit": 1},
            timeout=10,
        )
        resp.raise_for_status()
        markets = resp.json()
        if markets:
            return True, f"Connected — found market: {markets[0].get('question', '?')[:50]}"
        return True, "Connected — no active markets found"
    except Exception as e:
        return False, f"FAILED: {e}"


def check_polymarket_clob() -> tuple[bool, str]:
    """Test read-only CLOB access (no auth needed for public endpoints)."""
    try:
        import httpx

        resp = httpx.get(
            "https://clob.polymarket.com/markets",
            params={"limit": 1},
            timeout=10,
        )
        resp.raise_for_status()
        return True, "CLOB API accessible"
    except Exception as e:
        return False, f"FAILED: {e}"


def check_anthropic() -> tuple[bool, str]:
    """Test Anthropic API key with a minimal request."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key:
        return False, "API key not set"
    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        resp = client.messages.create(
            model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514"),
            max_tokens=10,
            messages=[{"role": "user", "content": "Say 'ok'"}],
        )
        return True, f"Connected — model: {resp.model}"
    except Exception as e:
        return False, f"FAILED: {e}"


def check_binance() -> tuple[bool, str]:
    """Test Binance API (public endpoint, no auth needed)."""
    try:
        import httpx

        resp = httpx.get(
            "https://api.binance.com/api/v3/klines",
            params={"symbol": "BTCUSDT", "interval": "1m", "limit": 1},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        if data:
            close_price = float(data[0][4])
            return True, f"Connected — BTC/USDT: ${close_price:,.2f}"
        return False, "No data returned"
    except Exception as e:
        return False, f"FAILED: {e}"


def check_fred() -> tuple[bool, str]:
    """Test FRED API key."""
    api_key = os.getenv("FRED_API_KEY", "")
    if not api_key:
        return False, "API key not set"
    try:
        import httpx

        resp = httpx.get(
            "https://api.stlouisfed.org/fred/series/observations",
            params={
                "series_id": "DGS3MO",
                "api_key": api_key,
                "file_type": "json",
                "limit": 1,
                "sort_order": "desc",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        obs = data.get("observations", [])
        if obs:
            return True, f"Connected — 3M T-Bill: {obs[0].get('value', '?')}%"
        return True, "Connected — no recent data"
    except Exception as e:
        return False, f"FAILED: {e}"


def check_database() -> tuple[bool, str]:
    """Test database connection and create tables."""
    try:
        from src.utils.db import init_db

        engine = init_db()
        return True, f"Tables created — {engine.url}"
    except Exception as e:
        return False, f"FAILED: {e}"


def main():
    console.print("\n[bold cyan]═══ POLYMARKET BTC BOT — PHASE 0 VERIFICATION ═══[/bold cyan]\n")

    # --- Environment Variables ---
    console.print("[bold]1. Environment Variables[/bold]")
    env_table = Table(show_header=True)
    env_table.add_column("Variable", style="cyan")
    env_table.add_column("Status")
    env_table.add_column("Value")

    env_checks = [
        ("POLY_PRIVATE_KEY", True),
        ("POLY_FUNDER_ADDRESS", False),
        ("POLY_API_KEY", True),
        ("POLY_API_SECRET", True),
        ("POLY_API_PASSPHRASE", True),
        ("ANTHROPIC_API_KEY", True),
        ("BINANCE_API_KEY", True),
        ("BINANCE_API_SECRET", True),
        ("FRED_API_KEY", True),
        ("DATABASE_URL", False),
        ("BOT_MODE", False),
    ]

    all_env_ok = True
    for name, secret in env_checks:
        ok, val = check_env_var(name, secret)
        status = "[green]✓[/green]" if ok else "[red]✗[/red]"
        if not ok:
            all_env_ok = False
        env_table.add_row(name, status, val)

    console.print(env_table)
    console.print()

    # --- API Connectivity ---
    console.print("[bold]2. API Connectivity[/bold]")
    api_table = Table(show_header=True)
    api_table.add_column("Service", style="cyan")
    api_table.add_column("Status")
    api_table.add_column("Details")

    api_checks = [
        ("Polymarket Gamma (read)", check_polymarket_read),
        ("Polymarket CLOB (read)", check_polymarket_clob),
        ("Anthropic / Claude", check_anthropic),
        ("Binance (BTC price)", check_binance),
        ("FRED (macro data)", check_fred),
        ("Database", check_database),
    ]

    all_api_ok = True
    for name, check_fn in api_checks:
        console.print(f"  Checking {name}...", end="")
        ok, detail = check_fn()
        status = "[green]✓[/green]" if ok else "[red]✗[/red]"
        if not ok:
            all_api_ok = False
        api_table.add_row(name, status, detail)
        console.print(f" {'✓' if ok else '✗'}")

    console.print()
    console.print(api_table)
    console.print()

    # --- Summary ---
    if all_env_ok and all_api_ok:
        console.print("[bold green]═══ ALL CHECKS PASSED — READY FOR PHASE 1 ═══[/bold green]\n")
    else:
        console.print("[bold yellow]═══ SOME CHECKS FAILED — SEE ABOVE ═══[/bold yellow]")
        console.print(
            "Fill in missing values in .env and re-run this script.\n"
            "Note: Polymarket CLOB credentials (POLY_API_KEY etc.) require\n"
            "running scripts/derive_api_keys.py after setting POLY_PRIVATE_KEY.\n"
        )

    # --- Wallet Reminder ---
    console.print("[bold]3. Manual Checks (can't be automated)[/bold]")
    console.print("  [ ] Did you make one manual trade on Polymarket with this wallet?")
    console.print("  [ ] Does the wallet have USDC on Polygon?")
    console.print("  [ ] Does the wallet have POL for gas (if using EOA)?")
    console.print()


if __name__ == "__main__":
    main()
