from pydantic_settings import SettingsConfigDict

from infrastructure.environment.base import BaseEnv


class Redis(BaseEnv):
    """Конфигурация Redis"""

    url: str

    model_config = SettingsConfigDict(env_prefix="REDIS_")
