# Bolt's Performance Journal - BTC 15-Minute Trading Bot

This journal tracks critical performance learnings and optimizations for the Polymarket BTC 15-minute trading bot.

## 2025-05-15 - [Initial Latency Audit]
**Learning:** The `_fetch_market_context` method in `bot.py` performs sequential network requests (Coinbase and Fear & Greed API) and creates/destroys `httpx.AsyncClient` sessions for every trade decision. This adds unnecessary latency (TCP/TLS handshake overhead) and blocks the pre-trade analysis. Additionally, `price_history` management using `list.pop(0)` is O(N) on a hot path (quote ticks).
**Action:** Transition to persistent data source sessions and parallelized fetching using `asyncio.gather`. Replace `list` with `collections.deque` for O(1) history management.
