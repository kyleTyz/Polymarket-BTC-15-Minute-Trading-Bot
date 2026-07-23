# Bolt's Performance Journal ⚡

## 2026-07-23 - Concurrency vs Sequential I/O in Tick-Processing Latency
**Learning:** In latency-sensitive high-frequency/tick systems, serializing API calls to external data sources (such as Coinbase price REST endpoint and News/Social sentiment index) incurs a cumulative roundtrip time penalty that multiplies latency. Running them concurrently with `asyncio.gather` reduces context gathering latency to the maximum of the two APIs rather than their sum.
**Action:** Always parallelize independent network requests or I/O calls using asynchronous execution primitives (like `asyncio.gather` or concurrent futures) to maximize performance.
