from uuid import UUID
from datetime import datetime
from dataclasses import dataclass

from domain.value_objects import Email, Username


@dataclass
class User:
    """
    User is a representation of a real-life user in the
    """

    id: UUID
    username: Username
    email: Email
    hashed_password: str
    created_at: datetime | None = None
    updated_at: datetime | None = None
    is_bot: bool = False
