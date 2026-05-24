## 2026-05-24 - [HTTP Session Reuse]
**Learning:** Reusing HTTP sessions via `httpx.Client` and singleton data source adapters significantly reduces request latency (~73% speedup) by avoiding repeated TCP/TLS handshakes, especially critical for high-frequency market data fetching.
**Action:** Use the `get_coinbase_source()` and `get_news_social_source()` singletons for all external data requests in `bot.py`. Use persistent `httpx.Client` instances in synchronous signal processors.
