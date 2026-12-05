from domain.errors.abstract.invalid_action import InvalidActionError


class UnexpectedGameActionError(InvalidActionError):
    default_message = "Недопустимое игровое действие"

    def __init__(
        self,
        provided: str | None = None,
        expected: str | None = None,
        message: str | None = None,
    ) -> None:
        self.provided = provided
        self.expected = expected
        if message is None and provided is not None and expected is not None:
            message = (
                f"Неверный ActionType: получен {provided}, ожидался {expected}"
            )
        super().__init__(message)
