## 2026-06-26 - [Latency reduction via parallelization and connection pooling]
**Learning:** External API metadata fetching (Coinbase Spot Price and Fear & Greed Index) was a significant bottleneck in the strategy's tick processing cycle. Sequential requests with per-request connection overhead took ~0.34s. Implementing persistent synchronous `httpx.Client` sessions and parallelizing these calls via `asyncio.gather` and `asyncio.to_thread` reduced steady-state latency to ~0.034s (~90% reduction).
**Action:** Always prefer parallelizing independent external I/O tasks and reuse persistent sessions across ticks to eliminate TCP/TLS handshake overhead.

## 2026-06-26 - [Persistent Sync Clients for Threaded Executors]
**Learning:** In architectures like NautilusTrader where tick processing might happen in transient event loops or threaded executors, `httpx.AsyncClient` can be difficult to persist across ticks because it is bound to the loop it was created in. Using a thread-safe singleton pattern with a persistent synchronous `httpx.Client` allows for stable connection pooling across multiple tick cycles.
**Action:** Use persistent synchronous clients managed by a singleton/factory for connection reuse in multi-threaded or multi-loop execution environments.

## 2026-06-26 - [Signal Processor Session Reuse]
**Learning:** Signal processors that make external API calls (e.g., `OrderBookImbalanceProcessor`, `DeribitPCRProcessor`) were creating fresh HTTP clients for every call, adding significant overhead (~0.42s total). Moving to a persistent client model reduced this to ~0.13s (~69% reduction).
**Action:** Implement resource cleanup methods (`stop()`) in signal processors and ensure they are called during the strategy lifecycle to manage persistent sessions safely.
