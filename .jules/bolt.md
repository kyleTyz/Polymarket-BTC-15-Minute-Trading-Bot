## 2026-05-25 - Persistent HTTP Sessions in Nautilus Strategies
**Learning:** Re-initializing `httpx.AsyncClient` or `httpx.Client` for every external data fetch in a trading loop (even every 15 minutes) introduces significant latency (~250-300ms) due to DNS, TCP, and TLS handshakes.
**Action:** Implement singleton data source adapters that check for existing sessions in `connect()` and reuse them. Maintain persistent clients in signal processors initialized during `__init__` and closed in `on_stop` or an explicit `close()` method.
