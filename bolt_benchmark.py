import asyncio
import time
from decimal import Decimal
from unittest.mock import MagicMock
import os
import sys
from pathlib import Path

# Add project to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot import IntegratedBTCStrategy

async def benchmark_fetch_market_context():
    # Setup
    strategy = IntegratedBTCStrategy(enable_grafana=False)
    strategy._yes_token_id = "0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174" # A dummy but valid-looking token ID

    # Populate price history to avoid division by zero
    for i in range(20):
        strategy.price_history.append(Decimal("0.5") + Decimal(str(i * 0.001)))

    # Connect data sources
    await strategy.news_source.connect()
    await strategy.coinbase_source.connect()

    print("Benchmarking _fetch_market_context (3 runs) with connected sessions...")

    durations = []
    for i in range(3):
        start_time = time.perf_counter()
        metadata = await strategy._fetch_market_context(Decimal("0.5"))
        end_time = time.perf_counter()
        duration = end_time - start_time
        durations.append(duration)
        print(f"Run {i+1}: {duration:.4f} seconds")

    avg_duration = sum(durations) / len(durations)
    print(f"Average Duration: {avg_duration:.4f} seconds")

    # Disconnect
    await strategy.news_source.disconnect()
    await strategy.coinbase_source.disconnect()

    return avg_duration

if __name__ == "__main__":
    try:
        asyncio.run(benchmark_fetch_market_context())
    except Exception as e:
        print(f"Benchmark failed: {e}")
        import traceback
        traceback.print_exc()
