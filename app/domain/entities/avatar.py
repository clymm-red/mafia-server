from uuid import UUID
from datetime import datetime
from dataclasses import dataclass

from domain.errors import InvalidAvatarError


@dataclass(frozen=True, slots=True)
class AvatarContent:
    """Содержимое аватарки, готовое к отдаче клиенту."""

    data: bytes
    content_type: str
    updated_at: datetime | None = None


@dataclass
class Avatar:
    user_id: UUID
    file_key: str
    file_name: str
    file_size: int
    content_type: str
    id: UUID | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.content_type.startswith("image/"):
            raise InvalidAvatarError("Only image files are allowed")

        if self.file_size > 5 * 1024 * 1024:  # 5 MB
            raise InvalidAvatarError("Avatar file size must be less than 5 MB")
