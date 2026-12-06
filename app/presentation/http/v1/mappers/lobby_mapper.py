from application.dto import LobbyDTO
from presentation.http.v1.responses import UserResponse, LobbyResponse
from presentation.http.v1.responses.user_response import avatar_url_for


def to_lobby_response(lobby: LobbyDTO) -> LobbyResponse:
    return LobbyResponse(
        id=lobby.id,
        admin_id=lobby.admin_id,
        max_players=lobby.max_players,
        participants=[
            UserResponse(
                id=user.id,
                name=user.name,
                email=user.email,
                avatar_url=avatar_url_for(user.id),
                is_bot=user.is_bot,
            )
            for user in lobby.participants
        ],
    )
