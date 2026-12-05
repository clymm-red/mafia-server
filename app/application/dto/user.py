from uuid import UUID
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class AuthenticatedUserDTO:
    id: UUID
    username: str
    email: str


@dataclass(frozen=True, slots=True)
class TokenPairDTO:
    access_token: str
    refresh_token: str


@dataclass(frozen=True, slots=True)
class RegisterUserResult:
    user: AuthenticatedUserDTO
    tokens: TokenPairDTO


@dataclass(frozen=True, slots=True)
class UserRoomDTO:
    room_id: str
    is_lobby: bool
