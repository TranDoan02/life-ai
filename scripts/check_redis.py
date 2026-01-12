import redis
from app.core.config import settings

def check_redis_queue():
    r = redis.from_url(settings.REDIS_URL)
    queue_len = r.llen("celery")
    print(f"Queue 'celery' length: {queue_len}")
    
    # Check if there are any messages (optional: inspect them)
    if queue_len > 0:
        messages = r.lrange("celery", 0, -1)
        print(f"Messages found in queue.")

if __name__ == "__main__":
    check_redis_queue()
