
import asyncio
import time
from decimal import Decimal
from bot import IntegratedBTCStrategy

async def benchmark():
    strategy = IntegratedBTCStrategy(test_mode=True)
    strategy._yes_token_id = "some-token-id"
    metadata = {
        'yes_token_id': "some-token-id",
        'tick_buffer': [],
        'spot_price': 63000.0,
        'sentiment_score': 50.0
    }

    print("Benchmarking OrderBookImbalanceProcessor...")
    start_time = time.perf_counter()
    strategy.orderbook_processor.process(Decimal("0.5"), [], metadata)
    print(f"OrderBook Latency: {time.perf_counter() - start_time:.4f} seconds")

    print("\nBenchmarking DeribitPCRProcessor...")
    start_time = time.perf_counter()
    strategy.deribit_pcr_processor.process(Decimal("0.5"), [], metadata)
    print(f"PCR Latency: {time.perf_counter() - start_time:.4f} seconds")

if __name__ == "__main__":
    asyncio.run(benchmark())
