from domain.errors.abstract.input_validation import InputValidationError


class InvalidRoleSetError(InputValidationError):
    default_message = "Некорректный набор ролей"
