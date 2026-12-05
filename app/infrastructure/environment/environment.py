from typing import Any, cast
from collections.abc import Mapping

from pydantic import ValidationError

from domain.exceptions import ConfigurationException
from infrastructure.logger import get_logger
from infrastructure.environment.base import BaseEnv
from infrastructure.environment.models.jwt import JWT
from infrastructure.environment.models.llm import LLMClient
from infrastructure.environment.models.redis import Redis
from infrastructure.environment.models.rustfs import RustFS
from infrastructure.environment.models.postgresql import PostgreSQL


class Environment:
    postgres: PostgreSQL
    redis: Redis
    jwt: JWT
    rustfs: RustFS
    llm: LLMClient

    def __init__(self) -> None:
        self.postgres = Environment.__load(PostgreSQL)
        self.redis = Environment.__load(Redis)
        self.jwt = Environment.__load(JWT)
        self.rustfs = Environment.__load(RustFS)
        self.llm = Environment.__load(LLMClient)

    @staticmethod
    def __load[T: BaseEnv](model: type[T]) -> T:
        try:
            return model()
        except ValidationError as e:
            model_name = model.__name__
            logger = get_logger(model_name)

            missing_fields = [
                Environment.__get_field_name(err)
                for err in e.errors()
                if err["type"] == "missing"
            ]

            logger.critical(
                "Нехватает переменных окружения: %s",
                missing_fields,
            )

            raise ConfigurationException(
                f"Model {model_name!r} missing env fields: {missing_fields}"
            ) from e

    @staticmethod
    def __get_field_name(details: Mapping[str, Any]) -> str:
        return ".".join(str(p) for p in details["loc"])


class _LazyEnvironment:
    """Читает настройки при первом обращении к атрибуту.

    Благодаря этому модуль можно импортировать без заполненного окружения:
    ``ConfigurationException`` возникает только тогда, когда настройки
    действительно нужны (при создании клиентов и сервисов).
    """

    __slots__ = ("_environment",)

    def __init__(self) -> None:
        self._environment: Environment | None = None

    def __getattr__(self, name: str) -> object:
        environment = self._environment
        if environment is None:
            environment = Environment()
            self._environment = environment

        return getattr(environment, name)


env: Environment = cast(Environment, _LazyEnvironment())
