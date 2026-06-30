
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

async def benchmark():
    strategy = IntegratedBTCStrategy(test_mode=True)
    # Mock price history
    strategy.price_history = [Decimal("50000") for _ in range(20)]

    print("Benchmarking _fetch_market_context sequential...")
    start_time = time.perf_counter()
    for i in range(3):
        print(f"Iteration {i+1}...")
        await strategy._fetch_market_context(Decimal("50500"))
    end_time = time.perf_counter()

    avg_time = (end_time - start_time) / 3
    print(f"Average time: {avg_time:.4f} seconds")

if __name__ == "__main__":
    asyncio.run(benchmark())
