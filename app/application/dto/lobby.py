from uuid import UUID
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UserDTO:
    id: UUID
    name: str
    email: str
    is_bot: bool = False


@dataclass(frozen=True, slots=True)
class LobbyDTO:
    id: str
    admin_id: UUID
    max_players: int
    participants: list[UserDTO]


@dataclass(frozen=True, slots=True)
class JoinLobbyResult:
    lobby: LobbyDTO
    was_added: bool


@dataclass(frozen=True, slots=True)
class LeaveLobbyResult:
    lobby_deleted: bool


@dataclass(frozen=True, slots=True)
class StartLobbyGameResult:
    game_id: str
