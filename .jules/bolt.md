## 2026-06-24 - [Persistent Connection Pooling and Parallel Context Fetching]
**Learning:** In environments where tick processing occurs in an executor thread (common in NautilusTrader strategies), cross-tick session persistence with `httpx.AsyncClient` is problematic because the client is bound to the event loop of the thread that created it. Persistent synchronous `httpx.Client` instances with thread-safe locking provide a robust way to achieve connection pooling (TCP/TLS reuse) across ticks, reducing external API latency from ~380ms to ~40ms.
**Action:** Use persistent synchronous HTTP clients for external metadata fetching in threaded execution models to leverage connection pooling without loop-binding conflicts.

## 2026-06-24 - [Parallelizing Context Acquisition]
**Learning:** Fetching independent external data points (e.g., spot price and sentiment index) sequentially introduces unnecessary latency. Using `asyncio.gather` with `asyncio.to_thread` allows these network-bound tasks to run in parallel while still being manageable from the strategy's async lifecycle methods.
**Action:** Always parallelize independent network requests using `asyncio.gather` to minimize the critical path of decision-making.
