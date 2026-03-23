"""
Alerts & Notifications
=======================
Sends trade alerts, risk warnings, and daily summaries.
Supports Telegram and Discord webhooks.

Set up when you reach Phase 4. Not critical for Phase 1-3.
"""

import httpx

from src.config import get_settings
from src.utils.logger import get_logger

log = get_logger("alerts")


async def send_alert(message: str, level: str = "info"):
    """
    Send an alert to all configured channels.

    Levels: info, warning, critical
    """
    settings = get_settings()

    # Telegram
    if settings.alerts.telegram_bot_token and settings.alerts.telegram_chat_id:
        await _send_telegram(
            settings.alerts.telegram_bot_token,
            settings.alerts.telegram_chat_id,
            message,
        )

    # Discord
    if settings.alerts.discord_webhook_url:
        await _send_discord(settings.alerts.discord_webhook_url, message, level)


async def _send_telegram(token: str, chat_id: str, message: str):
    """Send a Telegram message."""
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": chat_id, "text": message, "parse_mode": "Markdown"},
                timeout=10,
            )
    except Exception as e:
        log.error("telegram_failed", error=str(e))


async def _send_discord(webhook_url: str, message: str, level: str):
    """Send a Discord webhook message."""
    color_map = {"info": 3447003, "warning": 16776960, "critical": 15158332}
    try:
        async with httpx.AsyncClient() as client:
            await client.post(
                webhook_url,
                json={
                    "embeds": [
                        {
                            "title": f"🤖 Bot Alert ({level.upper()})",
                            "description": message,
                            "color": color_map.get(level, 3447003),
                        }
                    ]
                },
                timeout=10,
            )
    except Exception as e:
        log.error("discord_failed", error=str(e))


# Convenience functions for common alerts

async def alert_trade(direction: str, size: float, price: float, market: str):
    await send_alert(
        f"📊 **TRADE EXECUTED**\n"
        f"Direction: {direction}\n"
        f"Size: ${size:.2f}\n"
        f"Price: {price:.3f}\n"
        f"Market: {market}",
        level="info",
    )


async def alert_risk_breach(rule: str, value: float, limit: float):
    await send_alert(
        f"⚠️ **RISK LIMIT BREACHED**\n"
        f"Rule: {rule}\n"
        f"Current: {value}\n"
        f"Limit: {limit}\n"
        f"Bot is pausing trading.",
        level="critical",
    )


async def alert_daily_summary(trades: int, wins: int, pnl: float):
    emoji = "🟢" if pnl >= 0 else "🔴"
    await send_alert(
        f"{emoji} **DAILY SUMMARY**\n"
        f"Trades: {trades}\n"
        f"Wins: {wins}/{trades} ({wins/max(trades,1)*100:.0f}%)\n"
        f"P&L: ${pnl:+.2f}",
        level="info",
    )
