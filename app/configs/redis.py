from redis import asyncio as aioredis  # Bắt buộc dùng bản này để có await
from app.configs.settings import settings

redis_client = None

async def init_redis():
    """Khởi tạo kết nối Redis Async"""
    global redis_client
    try:
        # Khởi tạo client từ URL
        redis_client = aioredis.from_url(
            settings.REDIS_URL,
            decode_responses=False
        )
        # Với aioredis, ping() là một coroutine nên PHẢI có await
        await redis_client.ping() 
        print(f"Redis connection successful [{settings.REDIS_URL}]")
    except Exception as e:
        print(f"Error connecting to Redis: {e}")
        redis_client = None

def get_redis():
    """Lấy instance Redis"""
    global redis_client
    return redis_client

async def close_redis():
    """Đóng kết nối khi tắt server"""
    global redis_client
    if redis_client:
        await redis_client.aclose() # Dùng aclose cho bản async
        redis_client = None