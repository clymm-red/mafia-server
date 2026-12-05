from domain.exceptions import LLMException

from .cache import CacheException
from .storage import StorageException
from .database import DatabaseException
from .websocket import WebSocketException
from .configuration import ConfigurationException


INFRASTRUCTURE_EXCEPTIONS: tuple[type[Exception], ...] = (
    DatabaseException,
    CacheException,
    StorageException,
    LLMException,
    ConfigurationException,
    WebSocketException,
)


__all__ = [
    "INFRASTRUCTURE_EXCEPTIONS",
    "CacheException",
    "ConfigurationException",
    "DatabaseException",
    "LLMException",
    "StorageException",
    "WebSocketException",
]
