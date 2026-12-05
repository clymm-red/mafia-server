from domain.errors.abstract.invalid_action import InvalidActionError


class GameTargetRequiredError(InvalidActionError):
    default_message = "Не указана цель действия"
