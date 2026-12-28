from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from identity.core.cache import redis_client
from identity.core.db import get_db
from identity.models.user import User
from identity.repositories.auth_cache import AuthCache
from identity.repositories.user_repository import UserRepository
from identity.services.auth_service import AuthService

bearer_scheme=HTTPBearer()

def get_auth_service(db:Annotated[Session, Depends(get_db)])->AuthService:
    return AuthService(UserRepository(db), AuthCache(redis_client))

AuthServiceDep=Annotated[AuthService, Depends(get_auth_service)]

def get_token(credentials:Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)])->str:
    return credentials.credentials

TokenDep=Annotated[str, Depends(get_token)]

def get_current_user(token:TokenDep, service:AuthServiceDep)->User:
    return service.get_user(token)

CurrentUserDep=Annotated[User, Depends(get_current_user)]
