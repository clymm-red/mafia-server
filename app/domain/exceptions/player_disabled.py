from domain.exceptions.domain import DomainException


class PlayerDisabledException(DomainException):
    def __init__(
        self,
        message: str = "Ваше действие заблокировано",
    ):
        super().__init__(message)
