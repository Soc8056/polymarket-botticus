"""
Risk Management
================
Phase 4B module — enforces all risk limits. The bot CANNOT override these.

Hard Rules (from config/risk_limits.yaml):
  - Max position per trade
  - Max total exposure
  - Max daily/weekly loss → auto-stop
  - Max consecutive losses → auto-pause + alert
  - Volatility circuit breakers
  - News event blackout windows

Every trade signal passes through this module before execution.
If risk.approve(signal) returns False, the trade does not happen. Period.

Owner: You (the brake pedal)
"""

# TODO: Phase 4 implementation
