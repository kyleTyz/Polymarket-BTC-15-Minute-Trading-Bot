# Bolt's Performance Journal ⚡

## 2026-07-24 - Parallel External Data Fetching and Connection Pooling in Market Context
**Learning:** Instantiating, connecting, and disconnecting `httpx.AsyncClient` adapter instances (`CoinbaseDataSource` and `NewsSocialDataSource`) sequentially on every tick introduced substantial latency (~500ms - 1.0s) due to sequential HTTP requests and redundant TCP/TLS handshake overhead. By utilizing singleton adapter instances for persistent connection pooling and concurrently fetching Fear & Greed and Coinbase price data via `asyncio.gather`, tick retrieval latency is slashed by ~70-80%.
**Action:** Always reuse persistent connection singletons and favor concurrent fetching with `asyncio.gather` (using `return_exceptions=True` for failure isolation) when retrieving multiple external API resources.

## 2026-07-24 - Preventing Singleton Test State Contamination
**Learning:** The execution test suite (`test_execution.py`) failed because `test_risk_engine` contaminated the `RiskEngine` singleton's state (keeping a large $50.0 position in `_positions` and mutating the default `$1.0` limits). Subsequent tests in `test_execution_engine` inherited this mutated singleton state, resulting in unexpected trade rejections.
**Action:** Always clean up and reset singleton state (e.g. `_positions.clear()` and restoring original limits) in unit/integration tests to prevent cross-test pollution.
