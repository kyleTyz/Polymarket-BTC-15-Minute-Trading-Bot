
import asyncio
import time
from decimal import Decimal
from data_sources.coinbase.adapter import CoinbaseDataSource
from data_sources.news_social.adapter import NewsSocialDataSource

async def benchmark_sequential():
    print("Benchmarking Sequential Fetches...")
    start_time = time.perf_counter()

    # Coinbase
    coinbase = CoinbaseDataSource()
    await coinbase.connect()
    price = await coinbase.get_current_price()
    await coinbase.disconnect()

    # News/Social
    news = NewsSocialDataSource()
    await news.connect()
    fg = await news.get_fear_greed_index()
    await news.disconnect()

    end_time = time.perf_counter()
    print(f"Sequential Latency: {end_time - start_time:.4f} seconds")

async def benchmark_parallel():
    print("\nBenchmarking Parallel Fetches...")
    start_time = time.perf_counter()

    coinbase = CoinbaseDataSource()
    news = NewsSocialDataSource()

    await asyncio.gather(coinbase.connect(), news.connect())

    results = await asyncio.gather(
        coinbase.get_current_price(),
        news.get_fear_greed_index()
    )

    await asyncio.gather(coinbase.disconnect(), news.disconnect())

    end_time = time.perf_counter()
    print(f"Parallel Latency: {end_time - start_time:.4f} seconds")

if __name__ == "__main__":
    asyncio.run(benchmark_sequential())
    asyncio.run(benchmark_parallel())
