# Bolt's Performance Journal

## 2026-07-30 - [Initial Setup]
**Learning:** Found that Python virtual environment or system packages needed explicit installs. We initialized the environment cleanly with pip.
**Action:** Always verify environment requirements at the beginning of the workspace execution.

## 2026-07-30 - [Processor Connection Pooling]
**Learning:** Instantiating short-lived synchronous `httpx.Client` objects on every tick or interval inside signal processors (`DeribitPCRProcessor` and `OrderBookImbalanceProcessor`) creates massive overhead from TCP/TLS handshaking, socket allocations, and teardowns. Using a lazily-instantiated, persistent `httpx.Client` instance that persists across requests completely eliminates handshake latency.
**Action:** Always prefer persistent, reusable clients for external API/HTTP polling and provide a standard, defensive lifecycle cleanup hook (such as `stop()`) invoked during strategy teardown to release persistent resources cleanly.
