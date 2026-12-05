from domain.errors.abstract.conflict import ConflictError


class VotedDisabledTargetError(ConflictError):
    default_message = "Невозможно проголосовать за выбранного игрока"
