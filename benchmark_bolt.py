import asyncio
import time
from decimal import Decimal
from loguru import logger
import sys

# Ensure loguru is not too noisy during benchmarks
logger.remove()
logger.add(sys.stderr, level="WARNING")

async def benchmark():
    from data_sources.coinbase.adapter import get_coinbase_source, CoinbaseDataSource
    from data_sources.news_social.adapter import get_news_social_source, NewsSocialDataSource

    print("=" * 60)
    print("⚡ BOLT: BENCHMARKING METADATA FETCH LATENCY ⚡")
    print("=" * 60)

    # 1. Measure Baseline: Unpooled Sequential Fetching (simulates old bot.py approach)
    print("\nRunning baseline (Sequential, Unpooled HTTP requests)...")
    baseline_latencies = []
    for i in range(5):
        start_time = time.perf_counter()

        # NewsSocial fetch
        news_source = NewsSocialDataSource()
        await news_source.connect()
        fg = await news_source.get_fear_greed_index()
        await news_source.disconnect()

        # Coinbase fetch
        coinbase = CoinbaseDataSource()
        await coinbase.connect()
        spot = await coinbase.get_current_price()
        await coinbase.disconnect()

        end_time = time.perf_counter()
        latency = end_time - start_time
        baseline_latencies.append(latency)
        print(f"  Iteration {i+1}: {latency:.4f} seconds (F&G={fg is not None}, Spot={spot is not None})")

    avg_baseline = sum(baseline_latencies) / len(baseline_latencies)
    print(f"Average Baseline Latency: {avg_baseline:.4f}s")

    # 2. Measure Optimized: Parallel Synchronous Connection Pooling via thread pool
    print("\nPre-warming synchronous persistent connection pools...")
    get_coinbase_source().connect_sync()
    get_news_social_source().connect_sync()

    print("\nRunning Bolt Optimized (Parallel & Connection Pooled)...")
    optimized_latencies = []
    for i in range(5):
        start_time = time.perf_counter()

        # Perform both synchronous pooled fetches in parallel via thread pool
        async def fetch_fg():
            news_source = get_news_social_source()
            return await asyncio.to_thread(news_source.get_fear_greed_index_sync)

        async def fetch_spot():
            coinbase = get_coinbase_source()
            return await asyncio.to_thread(coinbase.get_current_price_sync)

        fg, spot = await asyncio.gather(fetch_fg(), fetch_spot())

        end_time = time.perf_counter()
        latency = end_time - start_time
        optimized_latencies.append(latency)
        print(f"  Iteration {i+1}: {latency:.4f} seconds (F&G={fg is not None}, Spot={spot is not None})")

    avg_optimized = sum(optimized_latencies) / len(optimized_latencies)
    print(f"Average Optimized Latency: {avg_optimized:.4f}s")

    # Disconnect pools
    get_coinbase_source().disconnect_sync()
    get_news_social_source().disconnect_sync()

    # 3. Summary & Comparison
    improvement_pct = (1.0 - (avg_optimized / avg_baseline)) * 100
    speedup = avg_baseline / avg_optimized

    print("\n" + "=" * 60)
    print("BENCHMARK SUMMARY")
    print("=" * 60)
    print(f"  Baseline Latency (unpooled, sequential): {avg_baseline:.4f}s")
    print(f"  Optimized Latency (pooled, parallel):    {avg_optimized:.4f}s")
    print(f"  ⚡ Speed Improvement:                    {improvement_pct:.1f}% reduction")
    print(f"  ⚡ Execution Speedup:                    {speedup:.2f}x faster")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(benchmark())
