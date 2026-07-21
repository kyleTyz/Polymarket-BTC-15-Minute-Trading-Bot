import asyncio
import time
from decimal import Decimal
from loguru import logger
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from bot import IntegratedBTCStrategy

# Suppress logs
logger.remove()
logger.add(sys.stderr, level="ERROR")

async def run_benchmark():
    print("=" * 60)
    print("BENCHMARK: _fetch_market_context LATENCY")
    print("=" * 60)

    # Instantiate strategy
    strategy = IntegratedBTCStrategy(enable_grafana=False, redis_client=None)

    # Populate price history with dummy data to satisfy min len check (20)
    strategy.price_history = [Decimal("0.5")] * 30

    print("Running baseline benchmark (10 iterations)...")
    latencies = []
    for i in range(1, 11):
        start_time = time.perf_counter()
        try:
            await strategy._fetch_market_context(Decimal("0.55"))
            duration = time.perf_counter() - start_time
            latencies.append(duration)
            print(f"Iteration {i:02d}: {duration:.4f} seconds")
        except Exception as e:
            print(f"Iteration {i:02d} failed: {e}")

    if latencies:
        avg_latency = sum(latencies) / len(latencies)
        min_latency = min(latencies)
        max_latency = max(latencies)
        print("-" * 60)
        print(f"Average Latency: {avg_latency:.4f} seconds")
        print(f"Min Latency:     {min_latency:.4f} seconds")
        print(f"Max Latency:     {max_latency:.4f} seconds")
        print("=" * 60)
    else:
        print("Benchmark failed.")

if __name__ == "__main__":
    asyncio.run(run_benchmark())
