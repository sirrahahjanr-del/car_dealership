from cachetools import TTLCache

vehicle_cache = TTLCache(maxsize=100,ttl=60)
user_cache = TTLCache(maxsize=50,ttl=60)