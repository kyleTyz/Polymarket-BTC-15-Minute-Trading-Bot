import asyncio
import time
from decimal import Decimal
from typing import Dict, Any
import sys
import os

# We avoid importing bot.py if it causes issues, and instead test the logic
# used in _fetch_market_context directly.

from data_sources.news_social.adapter import get_news_social_source
from data_sources.coinbase.adapter import get_coinbase_source
from loguru import logger

logger.remove()
logger.add(sys.stderr, level="WARNING")

async def mock_fetch_market_context_logic():
    news_source = get_news_social_source()
    coinbase_source = get_coinbase_source()

    # Persistent connections
    news_source.connect_sync()
    coinbase_source.connect_sync()

    print("\nBenchmarking Parallel Fetch Logic (Metadata)...")

    times = []
    # Warm up
    print("  Warming up...")
    await asyncio.gather(
        news_source.get_fear_greed_index(),
        coinbase_source.get_current_price()
    )

    for i in range(5):
        tick_start = time.time()
        await asyncio.gather(
            news_source.get_fear_greed_index(),
            coinbase_source.get_current_price()
        )
        t = time.time() - tick_start
        times.append(t)
        print(f"  Iteration {i+1} took {t:.4f}s")

    avg_time = sum(times) / 5
    print(f"Average time for parallel metadata fetch: {avg_time:.4f}s")

    news_source.disconnect_sync()
    coinbase_source.disconnect_sync()

if __name__ == "__main__":
    asyncio.run(mock_fetch_market_context_logic())
