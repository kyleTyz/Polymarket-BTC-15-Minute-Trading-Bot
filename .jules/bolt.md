## 2026-08-26 - Early exit for unconfigured CryptoPanic API calls
**Learning:** When external data sources like `NewsSocialDataSource.get_crypto_news` use dummy/placeholder API tokens (e.g. `YOUR_CRYPTOPANIC_API_KEY`), every tick request issues an HTTP call that fails with 403 Forbidden after ~50-200ms of unnecessary network latency.
**Action:** Always check whether API credentials are provided and valid before initiating external network requests; return cached data immediately if unconfigured to save latency and avoid unnecessary 403 HTTP exceptions.
