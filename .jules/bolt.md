## 2026-06-16 - Connection Pooling in Multi-threaded Async Architecture
**Learning:** In architectures where tasks run in executor threads (like NautilusTrader strategy ticks in `bot.py`), `httpx.AsyncClient` is difficult to persist because it is bound to the event loop of the thread that created it. Creating fresh clients per request adds ~200ms of TCP/TLS handshake latency. Persistent synchronous `httpx.Client` instances used via `asyncio.to_thread` provide a robust way to share connection pools across different threads/event loops.
**Action:** Use a singleton pattern with persistent synchronous `httpx.Client` for external API adapters in this codebase to achieve ~80% latency reduction.

## 2026-06-16 - Parallel Metadata Fetching
**Learning:** Sequential external API calls during a trading tick significantly increase decision latency.
**Action:** Parallelize independent metadata fetches using `asyncio.gather(..., return_exceptions=True)` and `asyncio.to_thread` to ensure the strategy makes decisions based on the most recent possible data without one slow API blocking others.
