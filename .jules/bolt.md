# Bolt's Journal

## 2026-07-19 - Synchronous Client Connection Pooling in Signal Processors
**Learning:** Signal processors that make synchronous external HTTP requests (e.g. to Polymarket CLOB or Deribit options API) inside the tick loop suffer from significant latency overhead (~100-200ms) if they spin up a new `httpx.Client` on every tick. This is caused by redundant TCP connection establishment and TLS handshakes.
**Action:** Re-use a single, persistent `httpx.Client` with connection pooling inside the signal processor subclass instance. Always add a custom `stop()` cleanup method to release and close the connection pool during the strategy's lifecycle shutdown (`on_stop`).
