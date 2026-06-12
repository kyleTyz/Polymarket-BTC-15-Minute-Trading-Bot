## 2026-06-12 - [Persistent Connection Pooling & Parallel Fetching]
**Learning:** Reusing a persistent synchronous `httpx.Client` for external API requests (Coinbase, Deribit, Polymarket) reduces latency by ~86% (from ~0.25s to ~0.035s) by eliminating repeated TCP/TLS handshake overhead. In the NautilusTrader environment where tick processing often happens in threads, synchronous clients are more stable than loop-bound asynchronous clients for cross-tick persistence.
**Action:** Always prefer persistent shared connection pools for external data fetching in strategy loops. Use `asyncio.gather` with `asyncio.to_thread` to parallelize these synchronous requests for maximum throughput.

## 2026-06-12 - [Nautilus Event Loop & Async Clients]
**Learning:** `httpx.AsyncClient` is bound to the event loop it was created in. Since Nautilus `bot.py` may run tick logic in an executor thread with fresh loops, a persistent `AsyncClient` will fail with a "RuntimeError: Event loop is closed".
**Action:** Use a persistent synchronous `httpx.Client` for connection pooling across threads/ticks in this specific architecture.
