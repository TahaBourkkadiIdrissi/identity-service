import secrets
from datetime import datetime, timezone
from uuid import UUID

from jwt import InvalidTokenError

from identity.core.config import setting
from identity.core.exceptions import EmailBlacklisted, InvalidCredentials, InvalidToken, TooManyLoginAttempts
from identity.core.security import create_jwt, decode_jwt, hash_password, verify_password
from identity.models.user import User
from identity.repositories.auth_cache import AuthCache
from identity.repositories.user_repository import UserRepository

# verified when the email is unknown, so both failures take the same time
DUMMY_HASH=hash_password(secrets.token_hex(16))

class AuthService:
    def __init__(self, users:UserRepository, cache:AuthCache):
        self.users=users
        self.cache=cache

    def signup(self, email:str, password:str)->User:
        self._reject_blacklisted(email)
        return self.users.add(User(email=email, hashed_password=hash_password(password)))

    def login(self, email:str, password:str, ip:str)->str:
        self._reject_blacklisted(email)
        attempts, retry_after=self.cache.count_login_attempt(email, ip, setting.LOGIN_WINDOW)
        if attempts>setting.LOGIN_MAX_ATTEMPTS:
            raise TooManyLoginAttempts(retry_after)

        user=self.users.get_by_email(email)
        password_ok=verify_password(user.hashed_password if user else DUMMY_HASH, password)
        if user is None or not password_ok:
            raise InvalidCredentials()

        self.cache.reset_login_attempts(email, ip)
        return create_jwt({'sub':str(user.id)})

    def get_user(self, token:str)->User:
        claims=self._read_token(token)
        user=self.users.get_by_id(UUID(claims['sub']))
        if user is None:
            raise InvalidToken()
        self._reject_blacklisted(user.email) # also blocks tokens issued before the blacklisting
        return user

    def logout(self, token:str)->None:
        claims=self._read_token(token)
        # keep the token on the revoked list only until it expires by itself
        ttl=int(claims['exp']-datetime.now(timezone.utc).timestamp())+1
        self.cache.revoke_token(claims['jti'], ttl)

    def _reject_blacklisted(self, email:str)->None:
        if self.cache.is_email_blacklisted(email):
            raise EmailBlacklisted()

    def _read_token(self, token:str)->dict:
        try:
            claims=decode_jwt(token)
            UUID(claims['sub'])
        except (InvalidTokenError, ValueError) as error:
            raise InvalidToken() from error
        if self.cache.is_token_revoked(claims['jti']):
            raise InvalidToken()
        return claims
