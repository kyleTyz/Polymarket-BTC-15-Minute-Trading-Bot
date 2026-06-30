"""
Coinbase Data Source Adapter
Fetches BTC price data from Coinbase Pro API
"""
import asyncio
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any
import httpx
from loguru import logger
import threading


class CoinbaseDataSource:
    """
    Coinbase Pro API data source for BTC price data.
    
    Provides:
    - Real-time BTC price
    - Order book data
    - Recent trades
    - 24h statistics
    """
    
    def __init__(
        self,
        base_url: str = "https://api.exchange.coinbase.com",
        product_id: str = "BTC-USD",
    ):
        """
        Initialize Coinbase data source.
        
        Args:
            base_url: Coinbase Pro API base URL
            product_id: Trading pair (default: BTC-USD)
        """
        self.base_url = base_url
        self.product_id = product_id
        self.session: Optional[httpx.Client] = None
        self._lock = threading.Lock()
        
        # Cache
        self._last_price: Optional[Decimal] = None
        self._last_update: Optional[datetime] = None
        
        logger.info(f"Initialized Coinbase data source for {product_id}")
    
    def connect_sync(self) -> bool:
        """
        Connect to Coinbase API synchronously.
        
        Returns:
            True if connection successful
        """
        with self._lock:
            if self.session is not None:
                return True
            try:
                self.session = httpx.Client(
                    base_url=self.base_url,
                    timeout=30.0,
                    headers={
                        "User-Agent": "PolymarketBot/1.0",
                        "Accept": "application/json",
                    }
                )

                # Test connection
                response = self.session.get(f"/products/{self.product_id}")
                response.raise_for_status()

                logger.info("✓ Connected to Coinbase API (Sync)")
                return True

            except Exception as e:
                logger.error(f"Failed to connect to Coinbase: {e}")
                self.session = None
                return False

    async def connect(self) -> bool:
        """Async wrapper for backward compatibility."""
        return self.connect_sync()
    
    def disconnect_sync(self) -> None:
        """Close connection synchronously."""
        with self._lock:
            if self.session:
                self.session.close()
                self.session = None
                logger.info("Disconnected from Coinbase API (Sync)")

    async def disconnect(self) -> None:
        """Async wrapper for backward compatibility."""
        self.disconnect_sync()
    
    def get_current_price_sync(self) -> Optional[Decimal]:
        """
        Get current BTC price synchronously.
        
        Returns:
            Current price or None if error
        """
        if not self.session:
            if not self.connect_sync():
                return None

        try:
            response = self.session.get(f"/products/{self.product_id}/ticker")
            response.raise_for_status()
            
            data = response.json()
            price = Decimal(str(data["price"]))
            
            self._last_price = price
            self._last_update = datetime.now()
            
            logger.debug(f"Coinbase BTC price: ${price:,.2f}")
            return price
            
        except Exception as e:
            logger.error(f"Error fetching Coinbase price: {e}")
            return None

    async def get_current_price(self) -> Optional[Decimal]:
        """Async wrapper for backward compatibility."""
        return self.get_current_price_sync()
    
    def get_order_book_sync(self, level: int = 2) -> Optional[Dict[str, Any]]:
        """
        Get order book data synchronously.
        
        Args:
            level: 1=best bid/ask, 2=top 50, 3=full book
            
        Returns:
            Order book dict with bids and asks
        """
        if not self.session:
            if not self.connect_sync():
                return None

        try:
            response = self.session.get(
                f"/products/{self.product_id}/book",
                params={"level": level}
            )
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "timestamp": datetime.now(),
                "bids": [
                    {"price": Decimal(b[0]), "size": Decimal(b[1])}
                    for b in data.get("bids", [])
                ],
                "asks": [
                    {"price": Decimal(a[0]), "size": Decimal(a[1])}
                    for a in data.get("asks", [])
                ],
            }
            
        except Exception as e:
            logger.error(f"Error fetching Coinbase order book: {e}")
            return None

    async def get_order_book(self, level: int = 2) -> Optional[Dict[str, Any]]:
        """Async wrapper for backward compatibility."""
        return self.get_order_book_sync(level)
    
    def get_24h_stats_sync(self) -> Optional[Dict[str, Any]]:
        """
        Get 24-hour statistics synchronously.
        
        Returns:
            Dict with open, high, low, volume, etc.
        """
        if not self.session:
            if not self.connect_sync():
                return None

        try:
            response = self.session.get(f"/products/{self.product_id}/stats")
            response.raise_for_status()
            
            data = response.json()
            
            return {
                "timestamp": datetime.now(),
                "open": Decimal(str(data["open"])),
                "high": Decimal(str(data["high"])),
                "low": Decimal(str(data["low"])),
                "volume": Decimal(str(data["volume"])),
                "last": Decimal(str(data["last"])),
            }
            
        except Exception as e:
            logger.error(f"Error fetching Coinbase 24h stats: {e}")
            return None

    async def get_24h_stats(self) -> Optional[Dict[str, Any]]:
        """Async wrapper for backward compatibility."""
        return self.get_24h_stats_sync()
    
    def get_recent_trades_sync(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent trades synchronously.
        
        Args:
            limit: Maximum number of trades to return
            
        Returns:
            List of recent trades
        """
        if not self.session:
            if not self.connect_sync():
                return []

        try:
            response = self.session.get(
                f"/products/{self.product_id}/trades",
                params={"limit": limit}
            )
            response.raise_for_status()
            
            data = response.json()
            
            trades = []
            for trade in data[:limit]:
                trades.append({
                    "timestamp": datetime.fromisoformat(trade["time"].replace("Z", "+00:00")),
                    "trade_id": trade["trade_id"],
                    "price": Decimal(str(trade["price"])),
                    "size": Decimal(str(trade["size"])),
                    "side": trade["side"],  # "buy" or "sell"
                })
            
            return trades
            
        except Exception as e:
            logger.error(f"Error fetching Coinbase trades: {e}")
            return []

    async def get_recent_trades(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Async wrapper for backward compatibility."""
        return self.get_recent_trades_sync(limit)
    
    def get_candles_sync(
        self,
        granularity: int = 300,  # 5 minutes
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get historical candles (OHLCV data) synchronously.
        
        Args:
            granularity: Candle size in seconds (60, 300, 900, 3600, 21600, 86400)
            limit: Number of candles to return
            
        Returns:
            List of candle data
        """
        if not self.session:
            if not self.connect_sync():
                return []

        try:
            response = self.session.get(
                f"/products/{self.product_id}/candles",
                params={"granularity": granularity}
            )
            response.raise_for_status()
            
            data = response.json()
            
            candles = []
            for candle in data[:limit]:
                # Format: [time, low, high, open, close, volume]
                candles.append({
                    "timestamp": datetime.fromtimestamp(candle[0]),
                    "open": Decimal(str(candle[3])),
                    "high": Decimal(str(candle[2])),
                    "low": Decimal(str(candle[1])),
                    "close": Decimal(str(candle[4])),
                    "volume": Decimal(str(candle[5])),
                })
            
            return candles
            
        except Exception as e:
            logger.error(f"Error fetching Coinbase candles: {e}")
            return []

    async def get_candles(
        self,
        granularity: int = 300,  # 5 minutes
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Async wrapper for backward compatibility."""
        return self.get_candles_sync(granularity, limit)
    
    @property
    def last_price(self) -> Optional[Decimal]:
        """Get cached last price."""
        return self._last_price
    
    @property
    def last_update(self) -> Optional[datetime]:
        """Get time of last price update."""
        return self._last_update
    
    def health_check_sync(self) -> bool:
        """
        Check if data source is healthy synchronously.
        
        Returns:
            True if healthy
        """
        try:
            price = self.get_current_price_sync()
            return price is not None
        except:
            return False

    async def health_check(self) -> bool:
        """Async wrapper for backward compatibility."""
        return self.health_check_sync()


# Singleton instance for easy import
_coinbase_instance: Optional[CoinbaseDataSource] = None

def get_coinbase_source() -> CoinbaseDataSource:
    """Get singleton instance of Coinbase data source."""
    global _coinbase_instance
    if _coinbase_instance is None:
        _coinbase_instance = CoinbaseDataSource()
    return _coinbase_instance
