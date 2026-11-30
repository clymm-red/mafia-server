from pydantic_settings import SettingsConfigDict

from infrastructure.environment.base import BaseEnv


class PostgreSQL(BaseEnv):
    """Конфигурация базы данных PostgreSQL"""

    drivername: str = "postgresql+asyncpg"
    user: str
    password: str
    host: str
    port: int
    db: str

    model_config = SettingsConfigDict(env_prefix="POSTGRES_")
