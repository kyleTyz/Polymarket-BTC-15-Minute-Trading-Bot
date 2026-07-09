import asyncio
import time
from decimal import Decimal
from typing import Dict, Any
import sys
import os

# Mocking parts of the bot to run the benchmark
from loguru import logger

# Add project to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# We need to mock nautilus_trader and other things that prevent import
from unittest.mock import MagicMock
sys.modules['nautilus_trader'] = MagicMock()
sys.modules['nautilus_trader.config'] = MagicMock()
sys.modules['nautilus_trader.live.node'] = MagicMock()
sys.modules['nautilus_trader.adapters.polymarket'] = MagicMock()
sys.modules['nautilus_trader.adapters.polymarket.factories'] = MagicMock()
sys.modules['nautilus_trader.trading.strategy'] = MagicMock()
sys.modules['nautilus_trader.model.identifiers'] = MagicMock()
sys.modules['nautilus_trader.model.enums'] = MagicMock()
sys.modules['nautilus_trader.model.objects'] = MagicMock()
sys.modules['nautilus_trader.model.data'] = MagicMock()
sys.modules['patch_gamma_markets'] = MagicMock()
sys.modules['patch_market_orders'] = MagicMock()

# Import the processors directly to avoid bot.py's dependencies if possible
from core.strategy_brain.signal_processors.orderbook_processor import OrderBookImbalanceProcessor
from core.strategy_brain.signal_processors.deribit_pcr_processor import DeribitPCRProcessor

def benchmark_processors():
    ob_processor = OrderBookImbalanceProcessor()
    pcr_processor = DeribitPCRProcessor()

    current_price = Decimal("0.55")
    history = [Decimal("0.5")] * 20
    metadata = {"yes_token_id": "0x1234567890abcdef"} # dummy

    print("\nBenchmarking Processors (Individual HTTP Requests)...")

    times_ob = []
    for i in range(5):
        tick_start = time.time()
        ob_processor.process(current_price, history, metadata)
        t = time.time() - tick_start
        times_ob.append(t)
        print(f"  OB Processor Iteration {i+1} took {t:.4f}s")
    print(f"Average time for OB Processor: {sum(times_ob) / 5:.4f}s")

    times_pcr = []
    for i in range(5):
        tick_start = time.time()
        pcr_processor.process(current_price, history, metadata)
        t = time.time() - tick_start
        times_pcr.append(t)
        print(f"  PCR Processor Iteration {i+1} took {t:.4f}s")
    print(f"Average time for PCR Processor: {sum(times_pcr) / 5:.4f}s")

if __name__ == "__main__":
    # Configure logger to be less noisy
    logger.remove()
    logger.add(sys.stderr, level="WARNING")

    benchmark_processors()
