## 2026-07-08 - Connection Pooling in Threaded Environments
**Learning:** In architectures where tasks run in executor threads (like NautilusTrader's strategy callbacks or custom timers), `httpx.AsyncClient` cannot be easily shared across ticks because it's bound to the event loop of the thread that created it. Persistent synchronous `httpx.Client` instances are more robust for connection pooling across multiple threads/ticks.
**Action:** Use synchronous connection pooling (`httpx.Client`) for long-lived data sources in the trading bot to avoid handshake latency and loop-binding issues.

## 2026-07-08 - Parallelizing Metadata Fetches
**Learning:** External API calls (Coinbase, Fear & Greed) are the primary latency bottleneck in the decision tick. Parallelizing them with `asyncio.gather` and `asyncio.to_thread` (for sync clients) reduces fetch time from sequential sum to max(individual times).
**Action:** Always parallelize external I/O in the market context fetching logic.
