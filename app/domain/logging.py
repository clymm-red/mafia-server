"""Нейтральная к инфраструктуре фабрика логгеров.

Доменный и прикладной слои используют ``get_logger`` отсюда и не зависят от
``infrastructure.logger``. Обработчики и форматтеры по-прежнему настраивает
инфраструктурный модуль, а здесь используется стандартный ``logging``.
"""

import logging
from typing import Literal, Protocol


LogLevel = Literal[10, 20, 30, 40, 50]


class Logger(Protocol):
    """Порт логирования; ему структурно соответствует ``logging.Logger``."""

    def debug(self, msg: object, *args: object) -> None: ...

    def info(self, msg: object, *args: object) -> None: ...

    def warning(self, msg: object, *args: object) -> None: ...

    def error(self, msg: object, *args: object) -> None: ...

    def exception(self, msg: object, *args: object) -> None: ...

    def critical(self, msg: object, *args: object) -> None: ...


def get_logger(name: str, level: LogLevel = 20) -> Logger:
    """Возвращает логгер с заданным именем и уровнем."""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    return logger
