# Bolt's Performance Journal

## 2026-08-02 - Skipping Unconfigured Network Requests in API Adapters
**Learning:** Hardcoded default credentials or API placeholder keys (like `"YOUR_CRYPTOPANIC_API_KEY"`) can cause adapters to unconditionally trigger doomed external API requests. These always fail with `403 Forbidden` or `401 Unauthorized` errors, incurring significant network, TCP/TLS handshake, DNS lookup, and error logging overhead (often >0.3-1s of latency).
**Action:** Always check if the configured API key is still the default/placeholder string or empty, and return cached or empty placeholders immediately to eliminate useless network round-trips and maximize performance.
