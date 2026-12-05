from domain.errors.abstract.conflict import ConflictError


class GameSetupError(ConflictError):
    default_message = "Не удалось подготовить игру"
