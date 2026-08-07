#!/usr/bin/env python3
"""
Benchmark context script to measure the latency reduction
from the concurrent fetching optimization in _fetch_market_context.
"""
import asyncio
import time
from decimal import Decimal
from loguru import logger

# Configure loguru to be less verbose during benchmark
logger.remove()
logger.add(lambda msg: print(msg, end=""), level="WARNING")

from data_sources.news_social.adapter import NewsSocialDataSource
from data_sources.coinbase.adapter import CoinbaseDataSource


async def run_sequential_baseline() -> float:
    """Simulates the old, unoptimized sequential fetching with redundant test connections."""
    start_time = time.perf_counter()

    # 1. Fetch News/Social
    try:
        news_source = NewsSocialDataSource()
        await news_source.connect(test_connection=True)
        _ = await news_source.get_fear_greed_index()
        await news_source.disconnect()
    except Exception as e:
        print(f"Error in baseline NewsSocial: {e}")

    # 2. Fetch Coinbase
    try:
        coinbase = CoinbaseDataSource()
        await coinbase.connect(test_connection=True)
        _ = await coinbase.get_current_price()
        await coinbase.disconnect()
    except Exception as e:
        print(f"Error in baseline Coinbase: {e}")

    return time.perf_counter() - start_time


async def run_concurrent_optimized() -> float:
    """Simulates the optimized, concurrent fetching without redundant test connections."""
    start_time = time.perf_counter()

    async def fetch_fg():
        try:
            news_source = NewsSocialDataSource()
            await news_source.connect(test_connection=False)
            fg = await news_source.get_fear_greed_index()
            await news_source.disconnect()
            return fg
        except Exception as e:
            print(f"Error in optimized NewsSocial: {e}")
            return None

    async def fetch_spot():
        try:
            coinbase = CoinbaseDataSource()
            await coinbase.connect(test_connection=False)
            spot = await coinbase.get_current_price()
            await coinbase.disconnect()
            return spot
        except Exception as e:
            print(f"Error in optimized Coinbase: {e}")
            return None

    # Parallel gather
    _, _ = await asyncio.gather(fetch_fg(), fetch_spot())

    return time.perf_counter() - start_time


async def main():
    print("=" * 70)
    print("⚡ BOLT: BENCHMARKING MARKET CONTEXT FETCHING LATENCY ⚡")
    print("=" * 70)
    print("Performing sequential baseline fetch (with test connection)...")
    baseline_time = await run_sequential_baseline()
    print(f"Baseline Time: {baseline_time:.4f} seconds")
    print("-" * 70)

    print("Performing concurrent optimized fetch (without redundant test connection)...")
    optimized_time = await run_concurrent_optimized()
    print(f"Optimized Time: {optimized_time:.4f} seconds")
    print("=" * 70)

    speedup = ((baseline_time - optimized_time) / baseline_time) * 100
    times_faster = baseline_time / optimized_time
    print(f"⚡ RESULT: Concurrent path is {times_faster:.2f}x faster!")
    print(f"⚡ Latency reduction: {speedup:.1f}%")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
