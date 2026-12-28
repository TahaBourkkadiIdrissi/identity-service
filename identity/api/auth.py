from fastapi import APIRouter, Request, status

from identity.api.dependencies import AuthServiceDep, CurrentUserDep, TokenDep
from identity.core.config import setting
from identity.models.user import User
from identity.schemas.auth import LoginRequest, SignupRequest, TokenResponse, UserResponse

router=APIRouter(prefix='/auth', tags=['auth'])

@router.post('/signup', status_code=status.HTTP_201_CREATED, response_model=UserResponse)
def signup(body:SignupRequest, service:AuthServiceDep)->User:
    return service.signup(body.email, body.password)

@router.post('/login')
def login(body:LoginRequest, request:Request, service:AuthServiceDep)->TokenResponse:
    ip=request.client.host if request.client else 'unknown'
    token=service.login(body.email, body.password, ip)
    return TokenResponse(access_token=token, expires_in=setting.JWT_EXPIRATION)

@router.get('/current', response_model=UserResponse)
def current(user:CurrentUserDep)->User:
    return user

@router.post('/logout', status_code=status.HTTP_204_NO_CONTENT)
def logout(token:TokenDep, service:AuthServiceDep)->None:
    service.logout(token)
