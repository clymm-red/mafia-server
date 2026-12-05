from uuid import UUID
from datetime import datetime
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class IssuedRoomTokenDTO:
    token: str
    jti: str
    expires_at: datetime


@dataclass(frozen=True, slots=True)
class RoomSessionDTO:
    user_id: UUID
    username: str
    room_id: str
    jti: str
