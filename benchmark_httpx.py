
import time
import httpx
from loguru import logger

def benchmark_no_pooling(url, iterations=10):
    start_time = time.time()
    for i in range(iterations):
        with httpx.Client(timeout=10.0) as client:
            resp = client.get(url)
            resp.raise_for_status()
            _ = resp.json()
    end_time = time.time()
    avg_time = (end_time - start_time) / iterations
    logger.info(f"No pooling - Average time: {avg_time:.4f}s")
    return avg_time

def benchmark_with_pooling(url, iterations=10):
    start_time = time.time()
    with httpx.Client(timeout=10.0) as client:
        for i in range(iterations):
            resp = client.get(url)
            resp.raise_for_status()
            _ = resp.json()
    end_time = time.time()
    avg_time = (end_time - start_time) / iterations
    logger.info(f"With pooling - Average time: {avg_time:.4f}s")
    return avg_time

if __name__ == "__main__":
    # Using a public API that is likely to be reachable and fast
    # Deribit might be better since it's used in the bot
    url = "https://www.deribit.com/api/v2/public/get_book_summary_by_currency?currency=BTC&kind=option"

    logger.info("Starting benchmarks...")
    try:
        avg_no_pool = benchmark_no_pooling(url)
        avg_pool = benchmark_with_pooling(url)

        reduction = (avg_no_pool - avg_pool) / avg_no_pool * 100
        logger.info(f"Latency reduction: {reduction:.2f}%")
    except Exception as e:
        logger.error(f"Benchmark failed: {e}")
