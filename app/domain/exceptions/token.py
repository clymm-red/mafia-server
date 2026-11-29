from typing import Literal

from domain.exceptions.app import AppException


class TokenException(AppException):
    """
    Исключение access или refresh токенов
    """

    def __init__(
        self,
        expected_token: Literal["access", "refresh"],
        message: str = "An unknown error with token provided",
    ):
        self.expected_token = expected_token
        super().__init__(message)
