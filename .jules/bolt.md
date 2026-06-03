
## 2026-06-03 - Event Loop Mismatch with Persistent Async Clients
**Learning:** In architectures where fresh event loops are created per task (e.g., this bot's tick processing in an executor thread), attempting to reuse a singleton `httpx.AsyncClient` across ticks results in `RuntimeError` because the client is bound to the loop that created it.
**Action:** Use persistent synchronous `httpx.Client` instances for components called within threads/executors to safely achieve connection pooling across the application lifecycle. For truly asynchronous paths, ensure the client lifecycle matches the loop lifecycle.
