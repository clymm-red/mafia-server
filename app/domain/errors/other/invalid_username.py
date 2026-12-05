from domain.errors.abstract.input_validation import InputValidationError


class InvalidUsernameError(InputValidationError):
    default_message = "Некорректное имя пользователя"
