class AppException(Exception):
    """
    Базовое исключение приложения
    """

    def __init__(self, message: str = "An unknown error occurred"):
        self.message = message
        super().__init__(message)
