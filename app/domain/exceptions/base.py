class DomainException(Exception):
    """Непредвиденная ошибка, не относящаяся к бизнес-логике."""

    def __init__(self, message: str = "Произошла неизвестная ошибка") -> None:
        self.message = message
        super().__init__(message)

    @property
    def type(self) -> str:
        return type(self).__name__.replace("Exception", "")
