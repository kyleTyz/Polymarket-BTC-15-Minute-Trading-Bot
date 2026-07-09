import asyncio
import time
from decimal import Decimal
from typing import Dict, Any
import sys
import os

# Mocking parts of the bot to run the benchmark
from loguru import logger

# Add project to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from bot import IntegratedBTCStrategy

async def benchmark_fetch_market_context():
    strategy = IntegratedBTCStrategy(enable_grafana=False)
    # Give it some history
    for i in range(20):
        strategy.price_history.append(Decimal("0.5") + Decimal(str(i * 0.001)))

    print("Benchmarking _fetch_market_context...")
    start_time = time.time()
    for i in range(5):
        tick_start = time.time()
        await strategy._fetch_market_context(Decimal("0.55"))
        print(f"  Iteration {i+1} took {time.time() - tick_start:.4f}s")

    avg_time = (time.time() - start_time) / 5
    print(f"Average time for _fetch_market_context: {avg_time:.4f}s")

def benchmark_processors():
    from core.strategy_brain.signal_processors.orderbook_processor import OrderBookImbalanceProcessor
    from core.strategy_brain.signal_processors.deribit_pcr_processor import DeribitPCRProcessor

    # Needs a real token id for a valid test, but we can measure overhead anyway
    # or use a dummy and just see how long the failure takes (still involves HTTP)

    ob_processor = OrderBookImbalanceProcessor()
    pcr_processor = DeribitPCRProcessor()

    current_price = Decimal("0.55")
    history = [Decimal("0.5")] * 20
    metadata = {"yes_token_id": "0x1234567890abcdef"} # dummy

    print("\nBenchmarking Processors...")

    start_time = time.time()
    for i in range(5):
        tick_start = time.time()
        ob_processor.process(current_price, history, metadata)
        print(f"  OB Processor Iteration {i+1} took {time.time() - tick_start:.4f}s")
    print(f"Average time for OB Processor: {(time.time() - start_time) / 5:.4f}s")

    start_time = time.time()
    for i in range(5):
        tick_start = time.time()
        pcr_processor.process(current_price, history, metadata)
        print(f"  PCR Processor Iteration {i+1} took {time.time() - tick_start:.4f}s")
    print(f"Average time for PCR Processor: {(time.time() - start_time) / 5:.4f}s")

if __name__ == "__main__":
    # Configure logger to be less noisy
    logger.remove()
    logger.add(sys.stderr, level="WARNING")

    asyncio.run(benchmark_fetch_market_context())
    benchmark_processors()
