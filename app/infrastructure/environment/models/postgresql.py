from pydantic import computed_field
from pydantic_settings import SettingsConfigDict
from sqlalchemy.engine import URL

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

    @computed_field
    @property
    def url(self) -> URL:
        return URL.create(
            drivername=self.drivername,
            username=self.user,
            password=self.password,
            host=self.host,
            port=self.port,
            database=self.db,
        )
