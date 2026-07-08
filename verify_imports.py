
from data_sources.coinbase.adapter import get_coinbase_source
from data_sources.news_social.adapter import get_news_social_source
import asyncio

print(f"Coinbase source: {get_coinbase_source()}")
print(f"News source: {get_news_social_source()}")

async def test_asyncio():
    print("Asyncio gather check...")
    await asyncio.gather(asyncio.sleep(0.1))
    print("Asyncio gather works.")

asyncio.run(test_asyncio())
