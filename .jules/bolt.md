## 2026-06-22 - [Broken Async Lifecycle in Threaded Executor]
**Learning:** Initializing persistent `httpx.AsyncClient` instances via `asyncio.run` inside a threaded executor (as used in bot.py for tick processing) binds the client to a transient event loop. This leads to `RuntimeError` when attempting to use or close the client from subsequent ticks or during strategy shutdown.
**Action:** Use persistent synchronous `httpx.Client` instances with explicit `connect_sync` and `disconnect_sync` methods to manage connection pooling safely across executor-driven ticks.
