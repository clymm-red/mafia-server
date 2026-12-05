from abc import ABC, abstractmethod


class ObjectStorage(ABC):
    """Порт объектного хранилища файлов."""

    @abstractmethod
    async def ensure_bucket(self) -> bool: ...

    @abstractmethod
    async def upload(self, key: str, data: bytes) -> None: ...

    @abstractmethod
    async def delete(self, key: str) -> None: ...

    @abstractmethod
    async def get_file(self, file_key: str) -> bytes: ...
