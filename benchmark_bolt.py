import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy

async def run_benchmark():
    print("Initializing strategy...")
    # Initialize mock caches so it doesn't crash on Nautilus calls
    strategy = IntegratedBTCStrategy(enable_grafana=False)

    # We will simulate price history
    strategy.price_history = [Decimal("0.5")] * 20

    print("\nWarm-up context fetch (connection caching active)...")
    start = time.perf_counter()
    metadata = await strategy._fetch_market_context(Decimal("0.5"))
    dur_warm = time.perf_counter() - start
    print(f"Warm-up duration: {dur_warm:.4f}s")

    print("\nSecond context fetch (reusing connections)...")
    start = time.perf_counter()
    metadata = await strategy._fetch_market_context(Decimal("0.5"))
    dur_cached = time.perf_counter() - start
    print(f"Second fetch duration: {dur_cached:.4f}s")

    # Clean up
    strategy.on_stop()

if __name__ == "__main__":
    asyncio.run(run_benchmark())
