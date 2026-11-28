import sys
import logging
from typing import Any
from collections.abc import Mapping

from pydantic import ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from infrastructure.logger import get_logger


class BaseEnv(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


class Redis(BaseEnv):
    """Конфигурация Redis"""

    url: str

    model_config = SettingsConfigDict(env_prefix="REDIS_")


class PostgreSQL(BaseEnv):
    """Конфигурация базы данных PostgreSQL"""

    drivername: str = "postgresql+asyncpg"
    user: str
    password: str
    host: str
    port: int
    db: str

    model_config = SettingsConfigDict(env_prefix="POSTGRES_")


class JWT(BaseEnv):
    """Конфигурация JWT"""

    algorithm: str
    secret_key: str

    model_config = SettingsConfigDict(env_prefix="JWT_")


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


class LLMClient(BaseEnv):
    api_key: str

    model_config = SettingsConfigDict(env_prefix="LLM_")


class EnvironmentError(RuntimeError):
    """Потеряли переменную окружения"""

    model_name: str
    missing_fields: list[str]

    def __init__(self, model_name: str, missing_fields: list[str]):
        super().__init__()
        self.model_name = model_name
        self.missing_fields = missing_fields


class Environment:
    postgres: PostgreSQL
    redis: Redis
    jwt: JWT
    rustfs: RustFS

    def __init__(self):
        self.postgres = Environment.__load(PostgreSQL)
        self.redis = Environment.__load(Redis)
        self.jwt = Environment.__load(JWT)
        self.rustfs = Environment.__load(RustFS)
        self.llm = Environment.__load(LLMClient)

    @staticmethod
    def read_or_exit():
        try:
            return Environment()
        except EnvironmentError:
            sys.exit(1)

    @staticmethod
    def __load[T: BaseEnv](model: type[T]) -> T:
        try:
            return model()
        except ValidationError as e:
            model_name = model.__name__
            logger = get_logger(model_name, logging.DEBUG)

            missing_fields = [
                Environment.__get_field_name(err)
                for err in e.errors()
                if err["type"] == "missing"
            ]

            logger.critical(
                "Нехватает переменных окружения: %s",
                missing_fields,
            )

            raise EnvironmentError(model_name, missing_fields)

    @staticmethod
    def __get_field_name(details: Mapping[str, Any]) -> str:
        return ".".join(str(p) for p in details["loc"])


env = Environment.read_or_exit()
