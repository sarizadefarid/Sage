import asyncio
import os

from dotenv import load_dotenv
from redis.asyncio import Redis

load_dotenv()

async def main():
    redis = Redis.from_url(
        os.getenv("REDIS_URL"),
        decode_responses=True,
    )

    try:
        result = await redis.ping()
        print("Redis connection:", result)
    finally:
        await redis.aclose()


asyncio.run(main())