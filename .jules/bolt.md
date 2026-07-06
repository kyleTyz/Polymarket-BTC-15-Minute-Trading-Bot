## 2026-07-06 - [HTTP Connection Pooling]
**Learning:** Reusing a persistent synchronous `httpx.Client` for external API requests in a multi-threaded/multi-loop environment (like NautilusTrader executor tasks) significantly reduces latency by avoiding repeated TCP/TLS handshakes.
**Action:** Always prefer persistent `httpx.Client` instances for signal processors or data adapters that make frequent network calls, and ensure they are properly closed in the strategy's `on_stop` lifecycle hook.
