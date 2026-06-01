## 2026-06-01 - [Optimized market context fetching via concurrency and session reuse]
**Learning:** Sequential network requests in high-frequency trading contexts (even 15-min intervals) create unnecessary latency. Combined with fresh client initialization for every request, it adds significant overhead (~300ms vs ~37ms).
**Action:** Use `asyncio.gather` for independent data fetches and maintain persistent `httpx.Client` / `httpx.AsyncClient` sessions via singletons or strategy-level state. Ensure proper cleanup in `on_stop` or `stop()` methods.
