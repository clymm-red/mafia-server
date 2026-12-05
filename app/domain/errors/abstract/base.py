from abc import ABC
from typing import Self, ClassVar


class DomainError(Exception, ABC):
    """Ожидаемая ошибка бизнес-логики (пользовательская ошибка).

    В отличие от DomainException описывает контролируемую ситуацию,
    которую можно вернуть клиенту в виде HTTP-ответа.
    """

    status_code: ClassVar[int] = 400
    default_message: ClassVar[str] = "Ошибка бизнес-логики"

    def __init__(self, message: str | None = None) -> None:
        self.message = message or self.default_message
        super().__init__(self.message)

    @property
    def type(self) -> str:
        return type(self).__name__.replace("Error", "")

    def __str__(self: Self) -> str:
        return self.message
