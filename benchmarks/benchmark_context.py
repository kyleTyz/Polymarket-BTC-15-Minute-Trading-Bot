
import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy

async def benchmark():
    strategy = IntegratedBTCStrategy(test_mode=True)
    # Mock some price history
    strategy.price_history = [Decimal("0.5")] * 20

    print("Benchmarking _fetch_market_context...")
    start_time = time.perf_counter()
    metadata = await strategy._fetch_market_context(Decimal("0.51"))
    end_time = time.perf_counter()

    print(f"Latency: {end_time - start_time:.4f} seconds")
    print(f"Metadata keys: {list(metadata.keys())}")

if __name__ == "__main__":
    asyncio.run(benchmark())
