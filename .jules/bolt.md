# Bolt's Journal ⚡

## 2026-07-28 - Persistent Connection Pooling in Sync Signal Processors
**Learning:** Re-creating a fresh `httpx.Client` inside signal processors on every tick causes high overhead and TCP/TLS handshake latency of ~70ms to ~100ms per external API request. Because signal processors like `OrderBookImbalanceProcessor` and `DeribitPCRProcessor` run on synchronous threads inside NautilusTrader event loop tasks, using persistent synchronous clients with connection pooling avoids loop-bound asynchronous limitations and significantly reduces latency.
**Action:** Implement lazy-initialized, thread-safe, persistent synchronous `httpx.Client` connection pools within signal processors, clean them up cleanly during the strategy's `on_stop` lifecycle hook, and include custom `User-Agent` headers to prevent rejection by external APIs.
