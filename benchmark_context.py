import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy

async def run_benchmark():
    print("=" * 60)
    print("RUNNING BENCHMARK ON MARKET CONTEXT FETCHING")
    print("=" * 60)

    # Instantiate the strategy (with Redis and Grafana disabled for clean testing)
    strategy = IntegratedBTCStrategy(redis_client=None, enable_grafana=False, test_mode=True)
    strategy.price_history = [Decimal("65000") for _ in range(30)]

    # 1. First iteration (includes initial TCP connection setup if not warmed up)
    print("\nWarm-up tick:")
    start_time = time.perf_counter()
    context = await strategy._fetch_market_context(Decimal("65000"))
    duration = time.perf_counter() - start_time
    print(f"Warm-up duration: {duration:.4f}s")

    # 2. Subsequent iterations (reusing the connection pool)
    iterations = 5
    print(f"\nRunning {iterations} benchmark ticks using pooled connections...")

    total_duration = 0.0
    for i in range(iterations):
        start_time = time.perf_counter()
        context = await strategy._fetch_market_context(Decimal("65000"))
        duration = time.perf_counter() - start_time
        print(f"  Tick {i+1} duration: {duration:.4f}s")
        total_duration += duration

    avg_duration = total_duration / iterations
    print("\n" + "=" * 60)
    print(f"BENCHMARK RESULTS:")
    print(f"  Average pooled tick context fetch latency: {avg_duration:.4f}s")
    print("=" * 60)

    # Clean up
    strategy.on_stop()

if __name__ == "__main__":
    asyncio.run(run_benchmark())
