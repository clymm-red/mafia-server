from domain.errors.abstract.input_validation import InputValidationError


class InvalidAvatarError(InputValidationError):
    default_message = "Некорректная аватарка"
