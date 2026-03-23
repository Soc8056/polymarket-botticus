"""
Whale Confirmation Layer
=========================
Phase 2E module — adjusts confidence based on whale positioning.

Logic:
  - Whales aligned with your signal → boost confidence, allow larger position
  - Whales opposed to your signal → reduce confidence, smaller position or skip
  - No whale activity → neutral, trade at base size

This is the "observe, don't predict" approach to psychology.
We're not trying to guess what whales will do — we're checking what they already did.

Owner: BOTH
"""

# TODO: Phase 2 implementation
