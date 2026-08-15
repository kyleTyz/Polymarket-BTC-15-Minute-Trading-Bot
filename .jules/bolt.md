## 2026-08-15 - Bypass CryptoPanic Network Calls When Unconfigured
**Learning:** Unconfigured placeholder API keys (e.g. `"YOUR_CRYPTOPANIC_API_KEY"`) in external adapter calls result in wasted network requests, 403 Forbidden errors, and unnecessary call latency (~53ms per call).
**Action:** Always validate that external API keys in data source adapters are properly configured before making HTTP requests, short-circuiting to cached data or empty payloads when keys are missing.
