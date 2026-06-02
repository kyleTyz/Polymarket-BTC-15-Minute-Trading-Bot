import asyncio
import time
from decimal import Decimal
import sys
import os
from loguru import logger

# Disable logger to not clutter output
logger.remove()

# Add current dir to path
sys.path.insert(0, os.getcwd())

from data_sources.news_social.adapter import NewsSocialDataSource
from data_sources.coinbase.adapter import CoinbaseDataSource

async def original_fetch():
    start = time.perf_counter()

    # News
    news_source = NewsSocialDataSource()
    await news_source.connect()
    fg = await news_source.get_fear_greed_index()
    await news_source.disconnect()

    # Coinbase
    coinbase = CoinbaseDataSource()
    await coinbase.connect()
    spot = await coinbase.get_current_price()
    await coinbase.disconnect()

    end = time.perf_counter()
    return end - start

async def concurrent_fetch_with_reuse(news_source, coinbase):
    start = time.perf_counter()

    # Concurrent fetch using pre-connected sources
    tasks = [
        news_source.get_fear_greed_index(),
        coinbase.get_current_price()
    ]
    results = await asyncio.gather(*tasks)

    end = time.perf_counter()
    return end - start

async def main():
    print("Benchmarking Market Context Fetching...")

    # Measure original way (3 times and average)
    original_times = []
    for i in range(3):
        print(f"Original run {i+1}...")
        t = await original_fetch()
        original_times.append(t)
        # Small sleep to avoid rate limits if any
        await asyncio.sleep(0.5)

    avg_original = sum(original_times) / len(original_times)
    print(f"Average Original Fetch Time: {avg_original:.4f}s")

    # Setup for optimized way
    news_source = NewsSocialDataSource()
    await news_source.connect()
    coinbase = CoinbaseDataSource()
    await coinbase.connect()

    # Measure optimized way (3 times and average)
    optimized_times = []
    for i in range(3):
        print(f"Optimized run {i+1}...")
        t = await concurrent_fetch_with_reuse(news_source, coinbase)
        optimized_times.append(t)
        await asyncio.sleep(0.5)

    avg_optimized = sum(optimized_times) / len(optimized_times)
    print(f"Average Optimized Fetch Time: {avg_optimized:.4f}s")

    improvement = (avg_original - avg_optimized) / avg_original * 100
    print(f"Improvement: {improvement:.2f}%")

    await news_source.disconnect()
    await coinbase.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
