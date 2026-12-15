from abc import ABC
from datetime import datetime

from pydantic import Field, BaseModel, ConfigDict, computed_field
from pydantic.alias_generators import to_camel


class BaseMessage(BaseModel, ABC):
    """
    Базовый конверт WebSocket-сообщения.

    `topic`, `event` и `payload` задаются в базовых классах сообщений и в
    конкретных наследниках.
    """

    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        from_attributes=True,
        extra="forbid",
    )

    @computed_field
    @property
    def event(self) -> str:
        return type(self).__name__.removesuffix("Message")

    def to_json(self) -> str:
        """Конвертация в JSON строку"""

        return self.model_dump_json(by_alias=True)
