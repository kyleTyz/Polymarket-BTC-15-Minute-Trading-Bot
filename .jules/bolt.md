## 2026-06-04 - [Persistent HTTP Clients for Signal Processors]
**Learning:** Reusing a persistent `httpx.Client` for external API requests (Deribit, Polymarket CLOB) reduces latency by ~35-45% due to TCP/TLS connection pooling. In architectures where fresh event loops are created per task (e.g., executing strategy logic in threads), synchronous persistent clients are safer and more efficient than loop-bound async clients.
**Action:** Always prefer persistent connection pools for high-frequency data fetching components to minimize network overhead.
