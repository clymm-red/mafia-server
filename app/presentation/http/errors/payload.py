from typing import TypedDict

from domain.errors import DomainError
from domain.exceptions import DomainException


class ErrorPayload(TypedDict):
    """Единый формат тела любой ошибки HTTP API."""

    type: str
    message: str


def to_payload(error: DomainError | DomainException) -> ErrorPayload:
    return {"type": error.type, "message": error.message}
