## 2026-07-13 - [Parallelized External Metadata Fetching]
**Learning:** Sequential network requests in the trading tick were the primary source of latency (~0.77s). By using `asyncio.gather` with `asyncio.to_thread` and persistent connection pooling, latency was reduced to ~0.39s. Creating new `httpx` clients per request is expensive due to TLS handshake overhead.
**Action:** Always prefer persistent connection pooling and parallel fetching for external API dependencies in high-frequency or latency-sensitive loops.

## 2026-07-13 - [Multi-threaded Signal Processing]
**Learning:** Running signal processors in parallel via `asyncio.to_thread` requires thread-safe state management. Signal processors that update internal counters or last-signal state need explicit locking.
**Action:** Use `threading.Lock` in base classes for any state shared across threads, even if the primary execution model is mostly sequential.
