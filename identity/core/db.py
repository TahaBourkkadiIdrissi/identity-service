from collections.abc import Iterator

from sqlalchemy import URL, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from identity.core.config import setting

# URL.create escapes special characters in the password
DATABASE_URL=URL.create(
    'postgresql+psycopg2',
    username=setting.POSTGRES_USER,
    password=setting.POSTGRES_PASSWORD,
    host=setting.POSTGRES_HOST,
    port=setting.POSTGRES_PORT,
    database=setting.POSTGRES_DB
)

engine=create_engine(DATABASE_URL, pool_pre_ping=True, connect_args={'connect_timeout':3})
SessionLocal=sessionmaker(bind=engine, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db()->Iterator[Session]:
    with SessionLocal() as session:
        yield session
