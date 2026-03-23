"""
Divergence Detector
====================
Phase 2D module — THE CORE OF THE BOT. This is where the money is (or isn't).

The Logic:
  your_probability = quantitative_model(data) + llm_adjustment
  crowd_probability = polymarket_price
  divergence = your_probability - crowd_probability

  if divergence > threshold  → BUY "Up"
  if divergence < -threshold → BUY "Down"
  if abs(divergence) < threshold → NO TRADE

The threshold starts at 0.08 (8 percentage points) and is recalibrated
by the self-learning loop in Phase 5.

Output: A TradeSignal object containing:
  - direction: "UP" or "DOWN" or None (no trade)
  - divergence: float (how far off the crowd is)
  - confidence: float (0-1, composite of quant confidence + LLM confidence)
  - suggested_size: float (position size from Kelly criterion)
  - reasoning: dict (full breakdown of all signal components)

Owner: BOTH — this is the joint brain, needs both perspectives
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TradeSignal:
    """Output of the divergence detector."""

    direction: Optional[str]  # "UP", "DOWN", or None
    divergence: float
    your_probability: float
    crowd_probability: float
    quant_probability: float
    llm_adjustment: float
    confidence: float
    whale_signal: str  # "aligned", "opposed", "neutral"
    suggested_size_usd: float
    reasoning: dict

    @property
    def should_trade(self) -> bool:
        return self.direction is not None

    def summary(self) -> str:
        if not self.should_trade:
            return f"NO TRADE — divergence {self.divergence:+.3f} below threshold"
        return (
            f"{self.direction} — divergence {self.divergence:+.3f}, "
            f"confidence {self.confidence:.2f}, "
            f"size ${self.suggested_size_usd:.2f}, "
            f"whale: {self.whale_signal}"
        )


# TODO: Phase 2 implementation — build the detector that combines all signals
