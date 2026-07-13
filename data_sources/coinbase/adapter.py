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
    
    _instance_lock = threading.Lock()
    _shared_client: Optional[httpx.Client] = None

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
        
        # Cache
        self._last_price: Optional[Decimal] = None
        self._last_update: Optional[datetime] = None
        
        logger.info(f"Initialized Coinbase data source for {product_id} (using connection pooling)")

    def _get_client(self) -> httpx.Client:
        """Get or create a thread-safe shared synchronous client for connection pooling."""
        if CoinbaseDataSource._shared_client is None:
            with CoinbaseDataSource._instance_lock:
                if CoinbaseDataSource._shared_client is None:
                    CoinbaseDataSource._shared_client = httpx.Client(
                        base_url=self.base_url,
                        timeout=10.0,
                        headers={
                            "User-Agent": "PolymarketBot/1.0",
                            "Accept": "application/json",
                        },
                        limits=httpx.Limits(max_connections=20, max_keepalive_connections=10)
                    )
        return CoinbaseDataSource._shared_client

    async def connect(self) -> bool:
        """
        Connect to Coinbase API (ensures shared client exists).
        
        Returns:
            True if connection successful
        """
        return self.connect_sync()

    def connect_sync(self) -> bool:
        """Synchronous version of connect."""
        try:
            client = self._get_client()
            # Minimal ping to verify connection
            resp = client.get(f"/products/{self.product_id}")
            resp.raise_for_status()
            logger.info("✓ Coinbase API connection pooled and verified")
            return True
        except Exception as e:
            logger.error(f"Failed to verify Coinbase connection: {e}")
            return False

    async def disconnect(self) -> None:
        """Close connection."""
        self.disconnect_sync()

    def disconnect_sync(self) -> None:
        """Close the shared client."""
        with CoinbaseDataSource._instance_lock:
            if CoinbaseDataSource._shared_client:
                CoinbaseDataSource._shared_client.close()
                CoinbaseDataSource._shared_client = None
                logger.info("Closed Coinbase shared connection pool")

    async def get_current_price(self) -> Optional[Decimal]:
        """
        Get current BTC price.
        
        Returns:
            Current price or None if error
        """
        return await asyncio.to_thread(self.get_current_price_sync)

    def get_current_price_sync(self) -> Optional[Decimal]:
        """Synchronous version of get_current_price using pooled connection."""
        try:
            client = self._get_client()
            response = client.get(f"/products/{self.product_id}/ticker")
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
    
    async def get_order_book(self, level: int = 2) -> Optional[Dict[str, Any]]:
        """
        Get order book data.
        
        Args:
            level: 1=best bid/ask, 2=top 50, 3=full book
            
        Returns:
            Order book dict with bids and asks
        """
        return await asyncio.to_thread(self.get_order_book_sync, level)

    def get_order_book_sync(self, level: int = 2) -> Optional[Dict[str, Any]]:
        """Synchronous version of get_order_book."""
        try:
            client = self._get_client()
            response = client.get(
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
    
    async def get_24h_stats(self) -> Optional[Dict[str, Any]]:
        """
        Get 24-hour statistics.
        
        Returns:
            Dict with open, high, low, volume, etc.
        """
        return await asyncio.to_thread(self.get_24h_stats_sync)

    def get_24h_stats_sync(self) -> Optional[Dict[str, Any]]:
        """Synchronous version of get_24h_stats."""
        try:
            client = self._get_client()
            response = client.get(f"/products/{self.product_id}/stats")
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
    
    async def get_recent_trades(self, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent trades.
        
        Args:
            limit: Maximum number of trades to return
            
        Returns:
            List of recent trades
        """
        return await asyncio.to_thread(self.get_recent_trades_sync, limit)

    def get_recent_trades_sync(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Synchronous version of get_recent_trades."""
        try:
            client = self._get_client()
            response = client.get(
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
    
    async def get_candles(
        self,
        granularity: int = 300,  # 5 minutes
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Get historical candles (OHLCV data).
        
        Args:
            granularity: Candle size in seconds (60, 300, 900, 3600, 21600, 86400)
            limit: Number of candles to return
            
        Returns:
            List of candle data
        """
        return await asyncio.to_thread(self.get_candles_sync, granularity, limit)

    def get_candles_sync(
        self,
        granularity: int = 300,  # 5 minutes
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """Synchronous version of get_candles."""
        try:
            client = self._get_client()
            response = client.get(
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
    
    @property
    def last_price(self) -> Optional[Decimal]:
        """Get cached last price."""
        return self._last_price
    
    @property
    def last_update(self) -> Optional[datetime]:
        """Get time of last price update."""
        return self._last_update
    
    async def health_check(self) -> bool:
        """
        Check if data source is healthy.
        
        Returns:
            True if healthy
        """
        try:
            price = await self.get_current_price()
            return price is not None
        except:
            return False


# Singleton instance for easy import
_coinbase_instance: Optional[CoinbaseDataSource] = None

def get_coinbase_source() -> CoinbaseDataSource:
    """Get singleton instance of Coinbase data source."""
    global _coinbase_instance
    if _coinbase_instance is None:
        _coinbase_instance = CoinbaseDataSource()
    return _coinbase_instance