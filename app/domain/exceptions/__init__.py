from .llm import LLMException
from .base import DomainException
from .cache import CacheException
from .storage import StorageException
from .database import DatabaseException
from .websocket import WebSocketException
from .configuration import ConfigurationException


UNEXPECTED_EXCEPTIONS: tuple[type[DomainException], ...] = (
    DatabaseException,
    CacheException,
    StorageException,
    LLMException,
    ConfigurationException,
    WebSocketException,
)


__all__ = [
    "UNEXPECTED_EXCEPTIONS",
    "CacheException",
    "ConfigurationException",
    "DatabaseException",
    "DomainException",
    "LLMException",
    "StorageException",
    "WebSocketException",
]
