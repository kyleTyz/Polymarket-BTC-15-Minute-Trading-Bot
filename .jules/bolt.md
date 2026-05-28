## 2026-05-28 - Concurrency and Session Reuse in Market Context Fetching
**Learning:** Sequential fetching of external data (Coinbase, Fear & Greed) with fresh HTTP connections for each request introduced significant latency (~310ms). Utilizing persistent `httpx.AsyncClient` sessions via a singleton pattern and fetching data concurrently with `asyncio.gather` reduced the latency to ~36ms (approx. 88% improvement).
**Action:** Always prefer persistent sessions and concurrent fetching for I/O-bound market context gathering. Ensure data sources provide singleton access and reuse `httpx` clients.
