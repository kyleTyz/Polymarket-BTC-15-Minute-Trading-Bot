"""
Benchmark script to measure latency of OrderBookImbalanceProcessor and DeribitPCRProcessor.
"""
import time
from decimal import Decimal
from core.strategy_brain.signal_processors.orderbook_processor import OrderBookImbalanceProcessor
from core.strategy_brain.signal_processors.deribit_pcr_processor import DeribitPCRProcessor


def benchmark():
    print("=" * 60)
    print("BENCHMARKING SIGNAL PROCESSORS LATENCY")
    print("=" * 60)

    # 1. OrderBookImbalanceProcessor
    ob_proc = OrderBookImbalanceProcessor()
    token_id = "10438101416972036506300438495048805210134015682977461971253457007421888497678"

    ob_times = []
    for i in range(5):
        t0 = time.perf_counter()
        ob_proc.process(Decimal("0.5"), [], {"yes_token_id": token_id})
        t1 = time.perf_counter()
        ob_times.append(t1 - t0)

    print(f"OrderBookImbalanceProcessor fetch times (s): {[round(x, 4) for x in ob_times]}")
    print(f"OrderBookImbalanceProcessor avg (s): {round(sum(ob_times)/len(ob_times), 4)}")
    print(f"OrderBookImbalanceProcessor warm avg (s): {round(sum(ob_times[1:])/len(ob_times[1:]), 4)}")

    # Cleanup if available
    if hasattr(ob_proc, "stop"):
        ob_proc.stop()

    print("-" * 60)

    # 2. DeribitPCRProcessor
    pcr_proc = DeribitPCRProcessor(cache_seconds=0)  # force fetch every time for benchmark
    pcr_times = []
    for i in range(5):
        t0 = time.perf_counter()
        pcr_proc.process(Decimal("0.5"), [], {})
        t1 = time.perf_counter()
        pcr_times.append(t1 - t0)

    print(f"DeribitPCRProcessor fetch times (s): {[round(x, 4) for x in pcr_times]}")
    print(f"DeribitPCRProcessor avg (s): {round(sum(pcr_times)/len(pcr_times), 4)}")
    print(f"DeribitPCRProcessor warm avg (s): {round(sum(pcr_times[1:])/len(pcr_times[1:]), 4)}")

    if hasattr(pcr_proc, "stop"):
        pcr_proc.stop()

    print("=" * 60)


if __name__ == "__main__":
    benchmark()
