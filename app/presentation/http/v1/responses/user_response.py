from uuid import UUID

from presentation.http.base_dto import BaseDTO


def avatar_url_for(user_id: UUID) -> str:
    return f"/users/{user_id}/avatar"


class UserResponse(BaseDTO):
    id: UUID
    name: str
    email: str
    avatar_url: str
    is_bot: bool = False
