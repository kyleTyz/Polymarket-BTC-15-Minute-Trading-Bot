import asyncio
import time
from decimal import Decimal
from loguru import logger
import sys
import os

# Disable logger output to make benchmark cleaner
logger.remove()
logger.add(sys.stderr, level="ERROR")

# Make sure we can import from local project
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from bot import IntegratedBTCStrategy
from data_sources.coinbase.adapter import CoinbaseDataSource, get_coinbase_source
from data_sources.news_social.adapter import NewsSocialDataSource, get_news_social_source

async def run_old_sequential():
    """Simulates the old sequential fetching behavior with new clients."""
    start = time.perf_counter()

    # 1. News/Social
    news = NewsSocialDataSource()
    await news.connect(test_connection=True)
    fg = await news.get_fear_greed_index()
    await news.disconnect()

    # 2. Coinbase
    cb = CoinbaseDataSource()
    await cb.connect(test_connection=True)
    spot = await cb.get_current_price()
    await cb.disconnect()

    duration = time.perf_counter() - start
    return duration, fg, spot

async def run_new_pooled(warmup=False):
    """Simulates the new pooled, concurrent fetching behavior."""
    start = time.perf_counter()

    news_source = get_news_social_source()
    coinbase = get_coinbase_source()

    # Connect concurrently (test_connection=False skips redundant pings)
    # The second time we call connect, it will return True immediately (0ms)
    await asyncio.gather(
        news_source.connect(test_connection=False),
        coinbase.connect(test_connection=False)
    )

    # Fetch concurrently
    results = await asyncio.gather(
        news_source.get_fear_greed_index(),
        coinbase.get_current_price()
    )

    duration = time.perf_counter() - start
    return duration, results[0], results[1]

async def main():
    print("=" * 70)
    print("⚡ BOLT BENCHMARK: Market Context Fetching Latency")
    print("=" * 70)
    print("Running sequential, unpooled fetches (Baseline)...")

    # Baseline sequentially (old way)
    old_durations = []
    for i in range(3):
        dur, fg, spot = await run_old_sequential()
        old_durations.append(dur)
        print(f"  Run {i+1}: {dur:.4f}s (F&G: {fg.get('value') if fg else 'N/A'}, Spot: {spot})")
    avg_old = sum(old_durations) / len(old_durations)

    print("-" * 70)
    print("Running concurrent, pooled fetches (Optimized, including warmup)...")

    # Warmup (first run of pooled)
    warmup_dur, fg, spot = await run_new_pooled(warmup=True)
    print(f"  Warmup Run (reused/initiated): {warmup_dur:.4f}s")

    print("-" * 70)
    print("Running concurrent, pooled fetches (Subsequent ticks)...")

    new_durations = []
    for i in range(5):
        dur, fg, spot = await run_new_pooled()
        new_durations.append(dur)
        print(f"  Tick {i+1}: {dur:.4f}s (F&G: {fg.get('value') if fg else 'N/A'}, Spot: {spot})")
    avg_new = sum(new_durations) / len(new_durations)

    # Disconnect
    news_source = get_news_social_source()
    coinbase = get_coinbase_source()
    await asyncio.gather(news_source.disconnect(), coinbase.disconnect())

    speedup = avg_old / avg_new
    saving = (1 - (avg_new / avg_old)) * 100

    print("=" * 70)
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"Baseline Sequential (Old):  {avg_old:.4f}s")
    print(f"Optimized Pooled (New):     {avg_new:.4f}s")
    print(f"⚡ Speedup:                 {speedup:.1f}x faster")
    print(f"⚡ Latency Reduction:       {saving:.1f}%")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
