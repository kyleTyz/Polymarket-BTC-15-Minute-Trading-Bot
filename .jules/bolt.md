# Bolt's Performance Journal

## 2026-07-31 - Synchronous Connection Pooling in Signal Processors
**Learning:** Reusing a single `httpx.Client` instance across multiple ticks reduces latency on external data requests (like Polymarket CLOB and Deribit Options API) from ~0.20s-0.22s down to ~0.12s-0.14s. Creating/destroying an `httpx.Client` for every request incurs massive TCP & TLS handshake overhead.
**Action:** Store the persistent synchronous `httpx.Client` in the processor instance, reuse it for all ticks, and implement a custom `stop()` cleanup method to close it during the strategy's shutdown lifecycle hook.
