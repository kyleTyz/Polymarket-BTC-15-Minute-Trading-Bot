## 2026-05-23 - [Parallel Market Data Ingestion]
**Learning:** Sequential network requests for market context (Fear & Greed, BTC spot price) added significant latency to the 15-minute trading cycle. Creating new `httpx.AsyncClient` instances on every call compounded this overhead with redundant TCP/TLS handshakes.
**Action:** Use `asyncio.gather` for parallel fetching and implement persistent sessions in data source adapters to minimize latency and resource usage.
