from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import text

from identity.api.auth import router as auth_router
from identity.core.cache import redis_client
from identity.core.db import Base, engine
from identity.core.exceptions import register_exception_handlers

@asynccontextmanager
async def lifespan(_: FastAPI):
    # creates missing tables only; it never alters an existing one
    Base.metadata.create_all(engine)
    yield
    redis_client.close()
    engine.dispose()

app = FastAPI(
    title='micros service from sign-in',
    lifespan=lifespan,
)
register_exception_handlers(app)
app.include_router(auth_router)

@app.get('/')
def index():
    return {'status': 'healthy'}

@app.get('/health')
def health():
    # a PostgreSQL or Redis failure becomes a 503 in the exception handlers
    with engine.connect() as connection:
        connection.execute(text('SELECT 1'))
    redis_client.ping()
    return {'status': 'healthy', 'postgres': 'up', 'redis': 'up'}

@app.post('/cache')
def store_in_cache():
    redis_client.incr('event', 1)
    return {'event':redis_client.get('event')}

@app.get('/cache')
def get_from_cache():
    return{
        'event' : redis_client.get('event')
    }
