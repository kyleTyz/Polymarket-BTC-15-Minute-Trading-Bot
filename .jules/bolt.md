# Bolt ⚡ Performance Journal

## 2026-08-18 - Concurrent Fetching and Session Pooling in Market Context
**Learning:** Instantiating new HTTP clients and fetching external metadata sequentially in `bot.py`'s `_fetch_market_context` adds massive latency (~330ms) on every market context update tick. Reusing persistent `httpx.AsyncClient` instances via singleton data source adapters (`get_news_social_source()` and `get_coinbase_source()`) along with concurrent execution via `asyncio.gather` reduces tick fetch latency to ~37ms.
**Action:** Always prefer singleton data sources with persistent HTTP connection pooling and parallel `asyncio.gather` requests for non-dependent external data fetches.
