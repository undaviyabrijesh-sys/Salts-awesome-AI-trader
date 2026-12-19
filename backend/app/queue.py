from redis import Redis
from rq import Queue
from .config import settings

redis_connection = Redis.from_url(settings.redis_url)
video_queue = Queue("video-learning", connection=redis_connection, default_timeout=60 * 60 * 8)
