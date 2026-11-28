import json
from typing import Any

import redis.asyncio as redis


REDIS_HOST = 'localhost'
PORT = 6379
REDIS_DB = 0

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=PORT,
    decode_responses=True,
    db=REDIS_DB

)

async def get_cache(key:str ):
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败:{e}")
        return None


async def get_json_cache(key:str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)  #序列化
        return None
    except Exception as e:
        print(f"获取json缓存失败:{e}")
        return None


async def set_cache(key:str, value:Any,expire:int = 3600) :
    try:
        if isinstance(value, (dict, list)):
            # 转字符串再存
            value = json.dumps(value, ensure_ascii=False)  # 中文正常保存
        await redis_client.setex(key, expire, value)
        return True
    except Exception as e:
        print(f"设置缓存失败：{e}")
        return False
