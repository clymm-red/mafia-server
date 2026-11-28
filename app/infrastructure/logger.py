import sys
import json
import logging
from typing import Any, Literal
from datetime import UTC, datetime


_HANDLER_NAME = "mafia-log"

_RESERVED_ATTRS = frozenset(
    {
        "args",
        "asctime",
        "color_message",  # uvicorn добавляет для раскраски в TTY
        "created",
        "exc_info",
        "exc_text",
        "filename",
        "funcName",
        "levelname",
        "levelno",
        "lineno",
        "message",
        "module",
        "msecs",
        "msg",
        "name",
        "pathname",
        "process",
        "processName",
        "relativeCreated",
        "stack_info",
        "taskName",
        "thread",
        "threadName",
    }
)

_RESET = "\033[0m"
_DIM = "\033[2m"
_KEY_COLOR = "\033[36m"  # cyan
_NAME_COLOR = "\033[35m"  # magenta
_MESSAGE_COLOR = "\033[32m"  # green
_TIME_FORMAT = "%H:%M:%S"

_LEVEL_COLORS = {
    "DEBUG": "\033[36m",  # cyan
    "INFO": "\033[32m",  # green
    "WARNING": "\033[33m",  # yellow
    "ERROR": "\033[31m",  # red
    "CRITICAL": "\033[31m\033[47m",  # red on white
}


class JsonFormatter(logging.Formatter):
    def __init__(self, color: bool | None = None) -> None:
        super().__init__()
        self._color = _supports_color() if color is None else color

    def format(self, record: logging.LogRecord) -> str:
        payload: dict = {
            "level": record.levelname,
            "message": record.getMessage(),
            "logger": record.name,
            "timestamp": datetime.fromtimestamp(
                record.created, UTC
            ).isoformat(),
        }

        # Поля, переданные через logger.info(..., extra={...})
        payload.update(
            {
                key: value
                for key, value in record.__dict__.items()
                if key not in _RESERVED_ATTRS and not key.startswith("_")
            }
        )

        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        if record.stack_info:
            payload["stack"] = record.stack_info

        if self._color:
            return self._colorize(payload, record.levelname)
        return json.dumps(payload, ensure_ascii=False, default=str)

    def _colorize(self, payload: dict[str, Any], level: str) -> str:
        items = []
        for key, value in payload.items():
            rendered = json.dumps(value, ensure_ascii=False, default=str)

            if key == "level":
                color = _LEVEL_COLORS.get(level, "")
            elif key == "logger":
                color = _NAME_COLOR
            elif key == "message":
                color = _MESSAGE_COLOR
            else:
                color = ""

            colored = f"{color}{rendered}{_RESET}" if color else rendered
            colored_key = (
                f"{_KEY_COLOR}{json.dumps(key, ensure_ascii=False)}{_RESET}"
            )
            items.append(f"{colored_key}: {colored}")

        return "{" + ", ".join(items) + "}"


class TextFormatter(logging.Formatter):
    """Однострочный формат: ``INFO:     14:48:06 logger - сообщение``."""

    def __init__(self, color: bool | None = None) -> None:
        super().__init__()
        self._color = _supports_color() if color is None else color

    def format(self, record: logging.LogRecord) -> str:
        level = record.levelname
        prefix = f"{level}".ljust(10)
        timestamp = datetime.fromtimestamp(record.created).strftime(
            _TIME_FORMAT
        )

        if self._color:
            color = _LEVEL_COLORS.get(level)
            if color:
                prefix = f"{color}{prefix}{_RESET}"
            timestamp = f"{_DIM}{timestamp}{_RESET}"

        name = record.name
        if self._color:
            name = f"{_NAME_COLOR}{name}{_RESET}"

        message = record.getMessage()
        line = f"{prefix}{timestamp} {name}{_DIM} - {_RESET}{message}"

        extras = [
            f"{key}={value}"
            for key, value in record.__dict__.items()
            if key not in _RESERVED_ATTRS and not key.startswith("_")
        ]

        if extras:
            line += " " + " ".join(extras)

        if record.exc_info:
            line += "\n" + self.formatException(record.exc_info)

        if record.stack_info:
            line += "\n" + self.formatStack(record.stack_info)

        return line


def _supports_color() -> bool:
    stream = sys.stderr
    supports = getattr(stream, "isatty", None)
    return bool(stream is not None and supports is not None and stream.isatty())


def _configure_logging() -> None:
    root = logging.getLogger()
    if any(
        getattr(handler, "name", None) == _HANDLER_NAME
        for handler in root.handlers
    ):
        return

    handler = logging.StreamHandler()
    handler.name = _HANDLER_NAME
    handler.setFormatter(TextFormatter())
    root.addHandler(handler)


_configure_logging()


def get_logger(
    name: str,
    level: Literal[10, 20, 30, 40, 50] = 20,
) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(level)
    return logger
