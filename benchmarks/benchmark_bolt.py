
import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy

async def benchmark():
    strategy = IntegratedBTCStrategy(test_mode=True)
    # Mock some price history
    strategy.price_history = [Decimal("0.5")] * 20
    # Mock YES token ID
    strategy._yes_token_id = "some-token-id"

    print("Benchmarking _fetch_market_context...")
    start_time = time.perf_counter()
    metadata = await strategy._fetch_market_context(Decimal("0.51"))
    context_time = time.perf_counter() - start_time
    print(f"Context Latency: {context_time:.4f} seconds")

    print("\nBenchmarking _process_signals...")
    start_time = time.perf_counter()
    # Mocking metadata to include what's needed
    metadata['yes_token_id'] = "some-token-id"
    signals = strategy._process_signals(Decimal("0.51"), metadata)
    process_time = time.perf_counter() - start_time
    print(f"Process Signals Latency: {process_time:.4f} seconds")

    print(f"\nTotal Network-related Latency: {context_time + process_time:.4f} seconds")

if __name__ == "__main__":
    asyncio.run(benchmark())
