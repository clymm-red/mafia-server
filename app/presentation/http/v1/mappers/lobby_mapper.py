from application.dto import LobbyDTO
from presentation.http.v1.responses import UserResponse, LobbyResponse


def to_lobby_response(lobby: LobbyDTO) -> LobbyResponse:
    return LobbyResponse(
        id=lobby.id,
        admin_id=lobby.admin_id,
        max_players=lobby.max_players,
        participants=[
            UserResponse(id=user.id, name=user.name, email=user.email)
            for user in lobby.participants
        ],
    )
