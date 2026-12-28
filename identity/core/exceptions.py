import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError
from sqlalchemy.exc import OperationalError

logger=logging.getLogger('uvicorn.error')

class AuthError(Exception):
    """Business error: the service raises it, the handler below turns it into HTTP."""
    status_code:int=status.HTTP_400_BAD_REQUEST
    detail:str='Authentication error'

    def __init__(self, headers:dict[str, str]|None=None):
        super().__init__(self.detail)
        self.headers=headers

class EmailAlreadyRegistered(AuthError):
    status_code=status.HTTP_409_CONFLICT
    detail='Email already registered'

class EmailBlacklisted(AuthError):
    status_code=status.HTTP_403_FORBIDDEN
    detail='This email is not allowed'

class InvalidCredentials(AuthError):
    status_code=status.HTTP_401_UNAUTHORIZED
    detail='Incorrect email or password'

class InvalidToken(AuthError):
    status_code=status.HTTP_401_UNAUTHORIZED
    detail='Invalid or expired token'

    def __init__(self):
        super().__init__(headers={'WWW-Authenticate':'Bearer'})

class TooManyLoginAttempts(AuthError):
    status_code=status.HTTP_429_TOO_MANY_REQUESTS
    detail='Too many login attempts, try again later'

    def __init__(self, retry_after:int):
        super().__init__(headers={'Retry-After':str(retry_after)})

def handle_auth_error(_:Request, error:Exception)->JSONResponse:
    assert isinstance(error, AuthError)
    return JSONResponse({'detail':error.detail}, error.status_code, error.headers)

def handle_unavailable(_:Request, error:Exception)->JSONResponse:
    logger.error('Dependency unavailable: %s', error)
    return JSONResponse({'detail':'Service temporarily unavailable'}, status.HTTP_503_SERVICE_UNAVAILABLE)

def register_exception_handlers(app:FastAPI)->None:
    app.add_exception_handler(AuthError, handle_auth_error)
    app.add_exception_handler(OperationalError, handle_unavailable)
    app.add_exception_handler(RedisError, handle_unavailable)
