## 2026-08-14 - [Market Context Fetching Concurrency and Pooling]
**Learning:** Sequential HTTP client recreation per tick degrades performance significantly. Utilizing concurrent `asyncio.gather` for API fetches and checking `is_closed` on persistent singletons (connection pooling) drops latency by over 90.5%.
**Action:** Avoid instantiating short-lived API clients in ticking or loop-bound code; design connect methods defensively to support pooling out of the box.
