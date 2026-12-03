from dishka import FromDishka
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from application.services import LobbyService, LobbyNotificationService
from domain.value_objects import RoleSet
from presentation.http.v1.requests import (
    LobbyKick,
    LobbyStart,
    CurrentUser,
    LobbyCreate,
)
from presentation.http.v1.responses import (
    LobbyResponse,
    LobbyKickResponse,
    LobbyLeaveResponse,
    LobbyStartResponse,
)


lobbies_router = APIRouter(prefix="/lobbies", tags=["lobbies"])


@lobbies_router.get(
    "/",
    response_model=list[LobbyResponse],
)
@inject
async def get_all_lobbies(
    lobby_service: FromDishka[LobbyService],
):
    lobbies = await lobby_service.get_all()
    return lobbies


@lobbies_router.post(
    "/",
    response_model=LobbyResponse,
)
@inject
async def create_lobby(
    req: LobbyCreate,
    lobby_service: FromDishka[LobbyService],
    current_user: FromDishka[CurrentUser],
):
    result = await lobby_service.create_lobby(req.max_players, current_user.id)
    return result


@lobbies_router.get(
    "/{lobby_id}",
    response_model=LobbyResponse,
)
@inject
async def get_lobby_by_id(
    lobby_id: str,
    lobby_service: FromDishka[LobbyService],
    _: FromDishka[CurrentUser],
):
    result = await lobby_service.get_lobby(lobby_id)
    return result


@lobbies_router.post(
    "/{lobby_id}/join",
    response_model=LobbyResponse,
)
@inject
async def join_lobby(
    lobby_id: str,
    lobby_service: FromDishka[LobbyService],
    lobby_notification_service: FromDishka[LobbyNotificationService],
    current_user: FromDishka[CurrentUser],
):
    result, was_added = await lobby_service.join_lobby(
        lobby_id, current_user.id
    )

    if was_added:
        await lobby_notification_service.user_joined(
            lobby_id, current_user.id, current_user.username
        )

    return result


@lobbies_router.post(
    "/{lobby_id}/leave",
    response_model=LobbyLeaveResponse,
)
@inject
async def leave_lobby(
    lobby_id: str,
    lobby_service: FromDishka[LobbyService],
    lobby_notification_service: FromDishka[LobbyNotificationService],
    current_user: FromDishka[CurrentUser],
):
    lobby_deleted = await lobby_service.leave_lobby(current_user.id, lobby_id)

    if lobby_deleted:
        await lobby_notification_service.lobby_deleted(lobby_id)
    else:
        await lobby_notification_service.user_left(
            lobby_id, current_user.id, current_user.username
        )

    return LobbyLeaveResponse(
        status="OK",
        message="User successfuly left the lobby",
        lobby_id=lobby_id,
    )


@lobbies_router.post(
    "/{lobby_id}/start",
    response_model=LobbyStartResponse,
)
@inject
async def start_lobby_game(
    lobby_id: str,
    req: LobbyStart,
    lobby_service: FromDishka[LobbyService],
    current_user: FromDishka[CurrentUser],
):
    game = await lobby_service.start_game(
        lobby_id, current_user.id, RoleSet(req.role_set)
    )

    return LobbyStartResponse(status="OK", game_id=game.id)


@lobbies_router.post(
    "/{lobby_id}/kick",
    response_model=LobbyKickResponse,
)
@inject
async def kick_lobby_user(
    lobby_id: str,
    req: LobbyKick,
    lobby_service: FromDishka[LobbyService],
    lobby_notification_service: FromDishka[LobbyNotificationService],
    current_user: FromDishka[CurrentUser],
):
    await lobby_service.kick_participant(
        lobby_id, current_user.id, req.target_id
    )
    await lobby_notification_service.user_kicked(lobby_id, req.target_id)

    return LobbyKickResponse(status="OK")
