from domain.errors.abstract.input_validation import InputValidationError


class InvalidEmailError(InputValidationError):
    default_message = "Некорректный email"
