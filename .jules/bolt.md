# Bolt's Journal - Critical Learnings Only

## 2026-08-01 - [Synchronous Connection Pooling in Signal Processors]
**Learning:** Instantiating a new `httpx.Client` inside signal processors (`OrderBookImbalanceProcessor`, `DeribitPCRProcessor`) on every tick causes heavy TCP/TLS handshake overhead (up to ~300ms per request). Maintaining a single persistent synchronous `httpx.Client` instance inside each processor and calling a standard `stop()` hook to close it at lifecycle termination maintains connection pooling and drastically reduces tick processing latencies.
**Action:** Always prefer reusing a persistent, shared client (with clean lifecycle management via `on_stop` / `stop()`) over recreating short-lived clients for recurring network requests.
