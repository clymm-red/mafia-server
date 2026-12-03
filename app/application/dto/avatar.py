from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AvatarFile:
    data: bytes
    content_type: str
    updated_at: datetime | None = None
