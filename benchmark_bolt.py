
import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy
from loguru import logger
import os

async def benchmark():
    # Mock strategy with necessary attributes
    strategy = IntegratedBTCStrategy(enable_grafana=False)

    # Pre-populate some history
    strategy.price_history = [Decimal("0.5")] * 20

    logger.info("Starting benchmark...")

    # Pre-warm
    from data_sources.coinbase.adapter import get_coinbase_source
    from data_sources.news_social.adapter import get_news_social_source
    get_coinbase_source().connect_sync()
    get_news_social_source().connect_sync()

    for i in range(3):
        logger.info(f"--- Iteration {i+1} ---")

        # 1. Benchmark _fetch_market_context
        start_time = time.time()
        context = await strategy._fetch_market_context(Decimal("0.52"))
        mid_time = time.time()

        # 2. Benchmark _process_signals
        signals = strategy._process_signals(Decimal("0.52"), context)
        end_time = time.time()

        ctx_dur = mid_time - start_time
        proc_dur = end_time - mid_time
        total_dur = end_time - start_time

        logger.info(f"Iteration {i+1}: Context={ctx_dur:.4f}s, Process={proc_dur:.4f}s, Total={total_dur:.4f}s")

    # Cleanup
    get_coinbase_source().disconnect_sync()
    get_news_social_source().disconnect_sync()

if __name__ == "__main__":
    asyncio.run(benchmark())
