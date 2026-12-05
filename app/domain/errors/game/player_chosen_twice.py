from domain.errors.abstract.conflict import ConflictError


class PlayerChosenTwiceError(ConflictError):
    default_message = "Запрещается выбирать игрока две ночи подряд"
