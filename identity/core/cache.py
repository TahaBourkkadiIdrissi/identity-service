from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry

from identity.core.config import setting

redis_client=Redis(
    host=setting.REDIS_HOST,
    port=setting.REDIS_PORT,
    decode_responses=True,
    socket_connect_timeout=2,
    socket_timeout=2,
    retry=Retry(NoBackoff(), 0) # fail fast: the default retries block a request for 20s+ when Redis is down
)
