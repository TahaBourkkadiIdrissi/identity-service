from redis import Redis

# Redis set managed by hand, emails in lowercase:
#   docker compose exec redis redis-cli SADD auth:blacklisted_emails spam@example.com
#   docker compose exec redis redis-cli SREM auth:blacklisted_emails spam@example.com
BLACKLISTED_EMAILS_KEY='auth:blacklisted_emails'

class AuthCache:
    """Auth state kept in Redis: revoked tokens, login attempts and blacklisted emails."""

    def __init__(self, redis:Redis):
        self.redis=redis

    def revoke_token(self, jti:str, ttl:int)->None:
        self.redis.set(f'auth:revoked:{jti}', 1, ex=ttl)

    def is_token_revoked(self, jti:str)->bool:
        return bool(self.redis.exists(f'auth:revoked:{jti}'))

    def is_email_blacklisted(self, email:str)->bool:
        return bool(self.redis.sismember(BLACKLISTED_EMAILS_KEY, email))

    def count_login_attempt(self, email:str, ip:str, window:int)->tuple[int, int]:
        """Count one more attempt; return (attempts, seconds before the counter resets)."""
        key=self._attempts_key(email, ip)
        with self.redis.pipeline() as pipe:
            pipe.incr(key)
            pipe.expire(key, window, nx=True) # nx: the window starts at the first attempt
            pipe.ttl(key)
            attempts, _, ttl=pipe.execute()
        return attempts, ttl

    def reset_login_attempts(self, email:str, ip:str)->None:
        self.redis.delete(self._attempts_key(email, ip))

    @staticmethod
    def _attempts_key(email:str, ip:str)->str:
        return f'auth:attempts:{email}:{ip}'
