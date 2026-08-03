# Bolt's Journal - Critical Performance Learnings Only

## 2026-08-03 - Persistent Connection Pooling & Unconfigured API Key Bypassing
**Learning:** Instantiating a new `httpx.Client` for every external HTTP request (e.g., in `OrderBookImbalanceProcessor` and `DeribitPCRProcessor`) incurs substantial TCP connection and TLS handshake latency overhead on every execution tick. Furthermore, making external HTTP requests to endpoints with placeholder or unconfigured API keys (like CryptoPanic) causes slow, failing REST requests (resulting in 403 Forbidden errors) that block the main execution paths.
**Action:** Always reuse a persistent synchronous `httpx.Client` session to enable connection pooling for repeat internal/external REST calls. Ensure external network requests are short-circuited/bypassed when API keys are unconfigured, avoiding needless latency and log pollution.
