## 2026-07-03 - [Connection Pooling and Parallel Fetching]
**Learning:** Reusing a persistent synchronous `httpx.Client` for external API requests within NautilusTrader's executor-driven ticks significantly reduces latency (by ~88% in this case) compared to creating new sessions or using loop-bound async clients. Parallel execution via `asyncio.gather` and `asyncio.to_thread` further optimizes fetching multiple independent data points.
**Action:** Always prefer persistent synchronous connection pooling when dealing with external metadata fetching in multi-threaded trading environments where async loop binding can be problematic.

## 2026-07-03 - [Test Robustness for Signal Metadata]
**Learning:** Signal processors might evolve to return different metadata keys (e.g., `extremeness` vs `divergence_pct`). Hardcoded key lookups in test suites can lead to fragile tests.
**Action:** Use defensive key checks (e.g., `if 'key' in metadata`) in test reporting logic to ensure the test suite remains functional as processor implementations change.
