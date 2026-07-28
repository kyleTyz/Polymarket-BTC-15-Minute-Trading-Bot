#!/usr/bin/env python3
"""
Benchmark script for Bolt ⚡ pooling optimizations.
Measures the latency of DeribitPCRProcessor and OrderBookImbalanceProcessor
consecutive requests to demonstrate the performance impact of persistent connection pooling.
"""
import sys
import os
import time
from decimal import Decimal
import httpx
from loguru import logger

# Add project root to python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.strategy_brain.signal_processors.deribit_pcr_processor import DeribitPCRProcessor
from core.strategy_brain.signal_processors.orderbook_processor import OrderBookImbalanceProcessor

# Configure logger to be quiet during benchmark
logger.remove()
logger.add(sys.stderr, level="ERROR")

def get_active_token_id() -> str:
    """Fetch an active btc-15m token id from Polymarket Gamma API."""
    try:
        resp = httpx.get("https://gamma-api.polymarket.com/markets?active=true&closed=false&limit=10")
        if resp.status_code == 200:
            for market in resp.json():
                slug = market.get("slug", "")
                if "btc" in slug.lower() and "15m" in slug.lower():
                    # Extract the yes token id
                    clob_token_ids = market.get("clobTokenIds")
                    if clob_token_ids:
                        import json
                        try:
                            tokens = json.loads(clob_token_ids) if isinstance(clob_token_ids, str) else clob_token_ids
                            if tokens:
                                return tokens[0]
                        except Exception:
                            pass
    except Exception:
        pass
    # Fallback default token_id
    return "20875317765181741544061858882570087754320739981881475713426162237039014167385"

def run_benchmark():
    print("=" * 80)
    print("⚡ BOLT BENCHMARK: Persistent Connection Pooling Latency Analysis ⚡")
    print("=" * 80)

    token_id = get_active_token_id()
    print(f"Target Polymarket CLOB Token ID: {token_id[:16]}...")
    print()

    # --- 1. OrderBookImbalanceProcessor Benchmark ---
    print("--- Running OrderBookImbalanceProcessor Benchmark (5 requests) ---")
    ob_processor = OrderBookImbalanceProcessor()

    ob_times = []
    for i in range(5):
        start = time.perf_counter()
        # Mock process call or fetch call
        book = ob_processor.fetch_order_book(token_id)
        duration = time.perf_counter() - start
        ob_times.append(duration)
        status = "Success" if book else "Failed"
        print(f"  Request {i+1}: {duration:.4f} seconds ({status})")

    ob_processor.stop()

    # --- 2. DeribitPCRProcessor Benchmark ---
    print("\n--- Running DeribitPCRProcessor Benchmark (5 requests) ---")
    pcr_processor = DeribitPCRProcessor(cache_seconds=0)  # Set cache to 0 to force fetching every time

    pcr_times = []
    for i in range(5):
        start = time.perf_counter()
        # Call fetch_pcr directly to bypass metadata requirements
        pcr_data = pcr_processor._fetch_pcr()
        duration = time.perf_counter() - start
        pcr_times.append(duration)
        status = "Success" if pcr_data else "Failed"
        print(f"  Request {i+1}: {duration:.4f} seconds ({status})")

    pcr_processor.stop()

    # --- Summary ---
    print("\n" + "=" * 80)
    print("BENCHMARK SUMMARY")
    print("=" * 80)

    print("OrderBookImbalanceProcessor (Polymarket CLOB):")
    print(f"  First Request (Establish Connection): {ob_times[0]:.4f}s")
    subsequent_ob = ob_times[1:]
    avg_subsequent_ob = sum(subsequent_ob) / len(subsequent_ob) if subsequent_ob else 0.0
    print(f"  Subsequent Request Avg (Pooled Connection): {avg_subsequent_ob:.4f}s")
    ob_reduction = ((ob_times[0] - avg_subsequent_ob) / ob_times[0]) * 100 if ob_times[0] > 0 else 0.0
    print(f"  ⚡ Latency Reduction: {ob_reduction:.1f}%")

    print("\nDeribitPCRProcessor (Deribit Options API):")
    print(f"  First Request (Establish Connection): {pcr_times[0]:.4f}s")
    subsequent_pcr = pcr_times[1:]
    avg_subsequent_pcr = sum(subsequent_pcr) / len(subsequent_pcr) if subsequent_pcr else 0.0
    print(f"  Subsequent Request Avg (Pooled Connection): {avg_subsequent_pcr:.4f}s")
    pcr_reduction = ((pcr_times[0] - avg_subsequent_pcr) / pcr_times[0]) * 100 if pcr_times[0] > 0 else 0.0
    print(f"  ⚡ Latency Reduction: {pcr_reduction:.1f}%")
    print("=" * 80)

if __name__ == "__main__":
    run_benchmark()
