"""
Derive Polymarket CLOB API Credentials
=======================================
This script uses your wallet's private key to derive L2 API credentials
needed for trading on Polymarket.

Prerequisites:
  - POLY_PRIVATE_KEY must be set in .env
  - The wallet must have made at least one manual trade on Polymarket

Usage: uv run python scripts/derive_api_keys.py

After running, copy the output values into your .env file.
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()

from rich.console import Console

console = Console()


def main():
    console.print("\n[bold cyan]═══ DERIVE POLYMARKET API CREDENTIALS ═══[/bold cyan]\n")

    private_key = os.getenv("POLY_PRIVATE_KEY", "")
    if not private_key:
        console.print("[red]ERROR: POLY_PRIVATE_KEY not set in .env[/red]")
        console.print("Set your wallet's private key first, then re-run this script.")
        sys.exit(1)

    funder = os.getenv("POLY_FUNDER_ADDRESS", "")
    chain_id = int(os.getenv("POLY_CHAIN_ID", "137"))
    sig_type = int(os.getenv("POLY_SIGNATURE_TYPE", "0"))

    console.print(f"Chain ID: {chain_id}")
    console.print(f"Signature Type: {sig_type}")
    console.print(f"Funder: {funder or '(not set — will use wallet address)'}")
    console.print()

    try:
        from py_clob_client.client import ClobClient

        client = ClobClient(
            host="https://clob.polymarket.com",
            key=private_key,
            chain_id=chain_id,
            signature_type=sig_type,
            funder=funder or None,
        )

        console.print("Deriving API credentials (this signs a message with your wallet)...")
        creds = client.create_or_derive_api_creds()

        console.print("\n[bold green]SUCCESS — Add these to your .env file:[/bold green]\n")
        console.print(f"POLY_API_KEY={creds.api_key}")
        console.print(f"POLY_API_SECRET={creds.api_secret}")
        console.print(f"POLY_API_PASSPHRASE={creds.api_passphrase}")
        console.print()
        console.print(
            "[yellow]WARNING: These are sensitive credentials. "
            "Do NOT share them or commit them to git.[/yellow]"
        )

    except ImportError:
        console.print("[red]ERROR: py-clob-client not installed.[/red]")
        console.print("Run: uv sync")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]ERROR: {e}[/red]")
        console.print(
            "\nCommon issues:\n"
            "  - Wallet hasn't made a manual trade on Polymarket yet\n"
            "  - Private key is in wrong format (should be hex, no 0x prefix)\n"
            "  - Network issues connecting to Polymarket API\n"
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
