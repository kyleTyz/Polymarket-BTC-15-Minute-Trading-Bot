## 2026-07-10 - Persistent HTTP Client for Signal Processors
**Learning:** Reusing an `httpx.Client` instance (connection pooling) significantly reduces latency for sequential API calls compared to creating a new client for every request. In this codebase, average latency for `OrderBookImbalanceProcessor` was reduced from ~0.21s to ~0.12s.
**Action:** Use persistent `httpx.Client` instances for data sources or processors that perform frequent external API requests. Ensure a `stop()` or `close()` method is implemented for lifecycle management.
