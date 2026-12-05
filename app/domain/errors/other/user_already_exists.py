from domain.errors.abstract.already_exists import ModelAlreadyExistsError


class UserAlreadyExistsError(ModelAlreadyExistsError):
    default_message = "Пользователь с таким именем или email уже существует"
