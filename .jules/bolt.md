## 2026-06-10 - [Persistent HTTP Sessions]
**Learning:** Reusing `httpx.Client` for external API requests significantly reduces latency (~30% in benchmarks, potentially more in production) due to TCP/TLS connection pooling. In environments where fresh event loops might be created (like Nautilus executors), using persistent synchronous clients is safer and still highly performant.
**Action:** Always prefer persistent sessions over per-request context managers for frequently called external APIs. Ensure proper cleanup in the strategy's `on_stop` hook.
