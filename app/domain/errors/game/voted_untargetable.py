from domain.errors.abstract.conflict import ConflictError


class VotedUntargetableError(ConflictError):
    default_message = "Запрещено голосовать за этого игрока"
