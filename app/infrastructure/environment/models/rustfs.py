from pydantic_settings import SettingsConfigDict

from infrastructure.environment.base import BaseEnv


class RustFS(BaseEnv):
    """Конфигурация RustFS"""

    volumes: str
    address: str
    console_address: str
    console_enable: str
    cors_allowed_origins: str
    console_cors_allowed_origins: str
    access_key: str
    secret_key: str
    bucket_name: str

    model_config = SettingsConfigDict(env_prefix="RUSTFS_")
