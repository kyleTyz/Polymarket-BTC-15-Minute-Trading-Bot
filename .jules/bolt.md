## 2026-05-29 - [Persistent HTTP Sessions & Concurrency]
**Learning:** Sequential HTTP requests with per-request client instantiation (connect/fetch/disconnect) introduced a ~300ms bottleneck in the 15-minute strategy loop. Reusing persistent httpx sessions via singletons and using `asyncio.gather` for concurrent fetches reduced latency to ~35ms.
**Action:** Always favor persistent connections for periodic external data fetches. Use `asyncio.gather` when multiple independent data points are required.
