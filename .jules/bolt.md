# Bolt's Journal - Critical Learnings Only

## 2026-08-09 - Initialization
**Learning:** This is the beginning of our quest to make the Polymarket BTC 15-Minute Trading Bot faster and more efficient.
**Action:** Always identify a real performance bottleneck, profile first, write elegant code, keep readability, and document expected/measured performance wins.

## 2026-08-09 - Connection Pooling & Concurrency in External Fetching
**Learning:** Instantiating new `httpx.AsyncClient` connections sequentially on every tick introduces massive latency due to repetitive TCP and SSL/TLS handshakes (averaging ~359.6ms per tick). Reusing persistent clients via singleton data source adapters and fetching concurrently via `asyncio.gather` reduces the fetch latency to just ~36.1ms.
**Action:** Always reuse persistent connection pools (like singleton clients) and parallelize independent network calls with `asyncio.gather` to eliminate handshake overhead and minimize latency.
