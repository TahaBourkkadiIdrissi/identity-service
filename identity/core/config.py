from pathlib import Path
from pydantic import Field
from pydantic_settings import SettingsConfigDict, BaseSettings

ENV_FILE=Path(__file__).resolve().parents[2] / '.env' # DevOps/.env

class Settings(BaseSettings):
    JWT_SECRET:str=Field(min_length=32)
    JWT_ALGORITHM:str
    JWT_EXPIRATION:int # seconds

    POSTGRES_HOST:str='localhost'
    POSTGRES_PORT:int=5432
    POSTGRES_DB:str
    POSTGRES_USER:str
    POSTGRES_PASSWORD:str

    REDIS_HOST:str='localhost'
    REDIS_PORT:int=6379

    LOGIN_MAX_ATTEMPTS:int=5
    LOGIN_WINDOW:int=300 # seconds

    model_config=SettingsConfigDict(
        env_file=ENV_FILE,
        extra='ignore'
    )
setting=Settings() # pyright: ignore[reportCallIssue]
