"""
Polymarket BTC Trading Bot — Main Entry Point
===============================================

Usage:
    uv run python -m src.main --mode paper      # Paper trading (no real money)
    uv run python -m src.main --mode collect     # Data collection only
    uv run python -m src.main --mode backtest    # Run backtester
    uv run python -m src.main --mode live        # LIVE TRADING (real money)
"""

import argparse
import sys

from dotenv import load_dotenv
from rich.console import Console

load_dotenv()

console = Console()

BANNER = """
╔═══════════════════════════════════════════════════╗
║       POLYMARKET BTC TRADING BOT v0.1.0           ║
║       ─────────────────────────────────            ║
║       "Observe the divergence, trade the gap"      ║
╚═══════════════════════════════════════════════════╝
"""


def parse_args():
    parser = argparse.ArgumentParser(description="Polymarket BTC Trading Bot")
    parser.add_argument(
        "--mode",
        choices=["paper", "live", "backtest", "collect"],
        default="paper",
        help="Run mode (default: paper)",
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Number of days for backtesting (default: 30)",
    )
    return parser.parse_args()


def confirm_live_mode() -> bool:
    """Triple confirmation before live trading. This is intentionally annoying."""
    console.print("\n[bold red]═══ WARNING: LIVE TRADING MODE ═══[/bold red]")
    console.print("[red]This will execute REAL trades with REAL money.[/red]\n")

    resp1 = input("Type 'I understand' to continue: ")
    if resp1.strip() != "I understand":
        return False

    from src.config import get_settings

    settings = get_settings()
    console.print(f"\nWallet: {settings.polymarket.funder_address}")
    console.print(f"Max position: ${settings.risk.max_position_size_usd}")
    console.print(f"Max daily loss: ${settings.risk.max_daily_loss_usd}")

    resp2 = input("\nType 'GO LIVE' to start trading: ")
    if resp2.strip() != "GO LIVE":
        return False

    return True


def main():
    args = parse_args()
    console.print(BANNER)
    console.print(f"[bold]Mode:[/bold] {args.mode}")

    # Initialize database
    from src.utils.db import init_db

    init_db()
    console.print("[green]✓[/green] Database initialized")

    if args.mode == "collect":
        console.print("\n[cyan]Starting data collection...[/cyan]")
        # TODO: Phase 1 — run data pipeline without trading
        console.print("[yellow]Phase 1 not yet implemented. Run verify_setup.py first.[/yellow]")

    elif args.mode == "backtest":
        console.print(f"\n[cyan]Running backtest ({args.days} days)...[/cyan]")
        # TODO: Phase 3 — backtesting engine
        console.print("[yellow]Phase 3 not yet implemented.[/yellow]")

    elif args.mode == "paper":
        console.print("\n[cyan]Starting paper trading...[/cyan]")
        console.print("[dim]No real money will be used. All trades are simulated.[/dim]")
        # TODO: Phase 3/4 — paper trading loop
        console.print("[yellow]Phase 3 not yet implemented.[/yellow]")

    elif args.mode == "live":
        if not confirm_live_mode():
            console.print("\n[yellow]Live mode cancelled.[/yellow]")
            sys.exit(0)
        console.print("\n[bold green]Starting live trading...[/bold green]")
        # TODO: Phase 4 — live trading loop
        console.print("[yellow]Phase 4 not yet implemented.[/yellow]")


if __name__ == "__main__":
    main()
