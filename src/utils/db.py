"""
Database models.
All tables the bot uses across all phases.
Tables are created lazily — they won't break anything if the data isn't there yet.
"""

from datetime import datetime

from sqlalchemy import (
    Column,
    DateTime,
    Float,
    Integer,
    String,
    Text,
    Boolean,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.config import get_settings


class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Phase 1: Data Pipeline Tables
# ---------------------------------------------------------------------------


class Market(Base):
    """Active and historical BTC Up/Down markets on Polymarket."""

    __tablename__ = "markets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    condition_id = Column(String, unique=True, nullable=False, index=True)
    question = Column(String, nullable=False)
    slug = Column(String)
    market_type = Column(String)  # "15min", "1hour", "daily", etc.
    token_id_up = Column(String)  # Yes/Up token ID
    token_id_down = Column(String)  # No/Down token ID
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    status = Column(String, default="active")  # active, resolved
    resolution = Column(String)  # "UP", "DOWN", or null if unresolved
    created_at = Column(DateTime, default=datetime.utcnow)


class PriceSnapshot(Base):
    """Time-series of Polymarket crowd probabilities for each market."""

    __tablename__ = "price_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    condition_id = Column(String, nullable=False, index=True)
    price_up = Column(Float)  # Crowd probability of UP (0-1)
    price_down = Column(Float)  # Crowd probability of DOWN (0-1)
    bid_depth_up = Column(Float)  # Total USDC on bid side for UP
    ask_depth_up = Column(Float)  # Total USDC on ask side for UP
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class BtcCandle(Base):
    """BTC/USDT price candles from Binance."""

    __tablename__ = "btc_candles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    interval = Column(String, nullable=False)  # "1m", "5m", "15m", "1h", "4h", "1d"
    open_time = Column(DateTime, nullable=False, index=True)
    open = Column(Float)
    high = Column(Float)
    low = Column(Float)
    close = Column(Float)
    volume = Column(Float)
    close_time = Column(DateTime)

    # Technical indicators (computed after ingestion)
    rsi_14 = Column(Float)
    macd = Column(Float)
    macd_signal = Column(Float)
    bb_upper = Column(Float)
    bb_lower = Column(Float)
    vwap = Column(Float)


class MacroIndicator(Base):
    """Macroeconomic data snapshots from FRED."""

    __tablename__ = "macro_indicators"

    id = Column(Integer, primary_key=True, autoincrement=True)
    indicator = Column(String, nullable=False)  # "DGS3MO", "FEDFUNDS", "CPIAUCSL", etc.
    value = Column(Float)
    date = Column(DateTime, nullable=False)
    fetched_at = Column(DateTime, default=datetime.utcnow)


class WhaleTrade(Base):
    """Large trades on BTC markets by tracked wallets."""

    __tablename__ = "whale_trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    wallet_address = Column(String, nullable=False, index=True)
    condition_id = Column(String, nullable=False)
    direction = Column(String)  # "UP" or "DOWN"
    size_usd = Column(Float)
    price = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)


# ---------------------------------------------------------------------------
# Phase 4: Trading Tables
# ---------------------------------------------------------------------------


class Trade(Base):
    """Every trade the bot makes (paper or live)."""

    __tablename__ = "trades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    trade_id = Column(String, unique=True, nullable=False)
    mode = Column(String, nullable=False)  # "paper" or "live"
    condition_id = Column(String, nullable=False, index=True)
    market_type = Column(String)  # "15min", "1hour", etc.
    direction = Column(String, nullable=False)  # "UP" or "DOWN"
    entry_price = Column(Float, nullable=False)
    position_size_usd = Column(Float, nullable=False)

    # Signal data at time of trade
    quant_probability = Column(Float)
    llm_adjustment = Column(Float)
    final_probability = Column(Float)
    crowd_probability = Column(Float)
    divergence = Column(Float)
    signal_confidence = Column(Float)
    whale_signal = Column(String)  # "aligned", "opposed", "neutral"

    # Market context at time of trade
    btc_price = Column(Float)
    rsi = Column(Float)
    macro_regime = Column(String)
    news_summary = Column(Text)

    # Outcome (filled after resolution)
    outcome = Column(String)  # "WIN", "LOSS", or null if pending
    exit_price = Column(Float)
    profit_usd = Column(Float)
    resolved_at = Column(DateTime)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)


class TradeAnalysis(Base):
    """Post-trade analysis results from the self-learning loop."""

    __tablename__ = "trade_analysis"

    id = Column(Integer, primary_key=True, autoincrement=True)
    batch_start = Column(Integer)  # Trade ID range start
    batch_end = Column(Integer)  # Trade ID range end
    num_trades = Column(Integer)
    win_rate = Column(Float)
    avg_profit = Column(Float)
    total_pnl = Column(Float)
    sharpe_ratio = Column(Float)

    # LLM analysis
    llm_analysis = Column(Text)  # Claude's strategy memo
    suggested_threshold = Column(Float)
    suggested_changes = Column(Text)  # JSON of proposed parameter changes
    changes_approved = Column(Boolean, default=False)
    approved_by = Column(String)  # Who approved the changes

    created_at = Column(DateTime, default=datetime.utcnow)


# ---------------------------------------------------------------------------
# Database connection
# ---------------------------------------------------------------------------


def get_engine():
    settings = get_settings()
    return create_engine(settings.bot.database_url, echo=False)


def get_session() -> Session:
    engine = get_engine()
    SessionLocal = sessionmaker(bind=engine)
    return SessionLocal()


def init_db():
    """Create all tables. Safe to call multiple times."""
    engine = get_engine()
    Base.metadata.create_all(engine)
    return engine
