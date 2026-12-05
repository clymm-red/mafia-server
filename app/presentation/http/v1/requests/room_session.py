from uuid import UUID

from domain.errors import RoomSessionInvalidError
from presentation.http.base_dto import BaseDTO


class RoomSession(BaseDTO):
    user_id: UUID
    room_id: str
    jti: str

    def ensure_matches(self, user_id: UUID, room_id: str) -> None:
        if self.user_id != user_id or self.room_id != room_id:
            raise RoomSessionInvalidError()
