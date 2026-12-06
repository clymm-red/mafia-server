from application.dto import UserDTO, LobbyDTO
from domain.entities.user import User
from domain.entities.lobby import Lobby


def to_user_dto(user: User) -> UserDTO:
    return UserDTO(
        id=user.id,
        name=str(user.username),
        email=str(user.email),
        is_bot=user.is_bot,
    )


def to_lobby_dto(lobby: Lobby) -> LobbyDTO:
    return LobbyDTO(
        id=lobby.id,
        admin_id=lobby.admin.id,
        max_players=lobby.max_players,
        participants=[to_user_dto(user) for user in lobby.participants],
    )
