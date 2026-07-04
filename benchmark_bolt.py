
import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy
import os
from dotenv import load_dotenv

load_dotenv()

async def benchmark_context():
    # Mocking redis_client
    strategy = IntegratedBTCStrategy(redis_client=None, enable_grafana=False)

    # Add some dummy history
    strategy.price_history = [Decimal("0.5")] * 20

    print("Benchmarking _fetch_market_context...")
    start_time = time.perf_counter()

    # Running 5 times to get an average
    iterations = 3
    for i in range(iterations):
        iter_start = time.perf_counter()
        context = await strategy._fetch_market_context(Decimal("0.55"))
        iter_end = time.perf_counter()
        print(f"Iteration {i+1}: {iter_end - iter_start:.4f}s")

    end_time = time.perf_counter()
    avg_time = (end_time - start_time) / iterations
    print(f"\nAverage time: {avg_time:.4f}s")

if __name__ == "__main__":
    asyncio.run(benchmark_context())
