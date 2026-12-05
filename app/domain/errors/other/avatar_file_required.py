from domain.errors.abstract.invalid_action import InvalidActionError


class AvatarFileRequiredError(InvalidActionError):
    default_message = "Не передан файл аватарки"
