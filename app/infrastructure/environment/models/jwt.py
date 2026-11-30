from pydantic_settings import SettingsConfigDict

from infrastructure.environment.base import BaseEnv


class JWT(BaseEnv):
    """Конфигурация JWT"""

    algorithm: str
    secret_key: str

    model_config = SettingsConfigDict(env_prefix="JWT_")
