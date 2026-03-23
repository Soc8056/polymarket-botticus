"""
Qualitative Analysis Layer (Claude LLM)
=========================================
Phase 2B module — synthesizes qualitative information into a probability adjustment.

What Claude Does:
  - Ingests: recent crypto news, macro news, social sentiment, on-chain anomalies
  - Outputs: a bounded adjustment factor (±0.10 max) with confidence and reasoning
  - Called every LLM_ANALYSIS_INTERVAL minutes (default 120), NOT per-market

Output Format (JSON):
  {
    "adjustment": 0.05,          # -0.10 to +0.10
    "confidence": 0.7,           # 0-1
    "regime": "bullish",         # bullish / bearish / neutral / uncertain
    "reasoning": "ETF inflows...",
    "key_factors": ["etf_inflows", "fed_hold"]
  }

Critical Constraints:
  - Adjustment bounded to ±0.10 — the quant model is the anchor, LLM is seasoning
  - System prompt is cached to minimize token costs
  - LLM does NOT predict price — it provides qualitative context adjustment

Owner: You (you understand what LLMs can and can't do)
"""

# TODO: Phase 2 implementation
