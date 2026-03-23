"""
Configuration loader.
Reads from .env file and environment variables.
"""

from pathlib import Path
from functools import lru_cache

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PolymarketConfig(BaseSettings):
    private_key: str = Field(default="", alias="POLY_PRIVATE_KEY")
    funder_address: str = Field(default="", alias="POLY_FUNDER_ADDRESS")
    api_key: str = Field(default="", alias="POLY_API_KEY")
    api_secret: str = Field(default="", alias="POLY_API_SECRET")
    api_passphrase: str = Field(default="", alias="POLY_API_PASSPHRASE")
    signature_type: int = Field(default=0, alias="POLY_SIGNATURE_TYPE")
    chain_id: int = Field(default=137, alias="POLY_CHAIN_ID")
    clob_url: str = Field(default="https://clob.polymarket.com", alias="POLY_CLOB_URL")
    gamma_url: str = Field(default="https://gamma-api.polymarket.com", alias="POLY_GAMMA_URL")
    data_url: str = Field(default="https://data-api.polymarket.com", alias="POLY_DATA_URL")
    ws_url: str = Field(
        default="wss://ws-subscriptions-clob.polymarket.com", alias="POLY_WS_URL"
    )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class AnthropicConfig(BaseSettings):
    api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")
    model: str = Field(default="claude-sonnet-4-20250514", alias="ANTHROPIC_MODEL")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class BinanceConfig(BaseSettings):
    api_key: str = Field(default="", alias="BINANCE_API_KEY")
    api_secret: str = Field(default="", alias="BINANCE_API_SECRET")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class FredConfig(BaseSettings):
    api_key: str = Field(default="", alias="FRED_API_KEY")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class AlertsConfig(BaseSettings):
    telegram_bot_token: str = Field(default="", alias="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: str = Field(default="", alias="TELEGRAM_CHAT_ID")
    discord_webhook_url: str = Field(default="", alias="DISCORD_WEBHOOK_URL")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class BotConfig(BaseSettings):
    mode: str = Field(default="paper", alias="BOT_MODE")
    database_url: str = Field(default="sqlite:///data/trades.db", alias="DATABASE_URL")
    llm_analysis_interval: int = Field(default=120, alias="LLM_ANALYSIS_INTERVAL")
    divergence_threshold: float = Field(default=0.08, alias="DIVERGENCE_THRESHOLD")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class RiskLimits:
    """Loads risk limits from YAML config."""

    def __init__(self, path: str = "config/risk_limits.yaml"):
        with open(path) as f:
            self._data = yaml.safe_load(f)

    def __getattr__(self, name: str):
        if name.startswith("_"):
            return super().__getattribute__(name)
        try:
            return self._data[name]
        except KeyError:
            raise AttributeError(f"No risk limit named '{name}'")


class Settings:
    """Top-level settings container. Access everything from here."""

    def __init__(self):
        self.polymarket = PolymarketConfig()
        self.anthropic = AnthropicConfig()
        self.binance = BinanceConfig()
        self.fred = FredConfig()
        self.alerts = AlertsConfig()
        self.bot = BotConfig()
        self.risk = RiskLimits()


@lru_cache()
def get_settings() -> Settings:
    return Settings()
