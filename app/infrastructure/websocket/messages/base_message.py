from datetime import datetime

from pydantic import Field, BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class BaseMessage(BaseModel):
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

    def to_json(self) -> str:
        """Конвертация в JSON строку"""

        return self.model_dump_json(by_alias=True)
