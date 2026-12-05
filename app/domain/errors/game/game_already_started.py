from domain.errors.abstract.conflict import ConflictError


class GameAlreadyStartedError(ConflictError):
    default_message = "Игра уже запущена"
