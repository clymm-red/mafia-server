from dishka import FromDishka
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from domain.ports import EventBus
from domain.events import (
    UserLeftEvent,
    UserJoinedEvent,
    UserKickedEvent,
    LobbyDeletedEvent,
)
from application.services import LobbyService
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
    event_bus: FromDishka[EventBus],
    current_user: FromDishka[CurrentUser],
):
    result, was_added = await lobby_service.join_lobby(
        lobby_id, current_user.id
    )

    if was_added:
        await event_bus.publish(
            UserJoinedEvent(
                lobby_id=lobby_id,
                user_id=current_user.id,
                username=current_user.username,
            )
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
    event_bus: FromDishka[EventBus],
    current_user: FromDishka[CurrentUser],
):
    lobby_deleted = await lobby_service.leave_lobby(current_user.id, lobby_id)

    if lobby_deleted:
        await event_bus.publish(LobbyDeletedEvent(lobby_id=lobby_id))
    else:
        await event_bus.publish(
            UserLeftEvent(
                lobby_id=lobby_id,
                user_id=current_user.id,
                username=current_user.username,
            )
        )

    return LobbyLeaveResponse(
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

    return LobbyStartResponse(game_id=game.id)


@lobbies_router.post(
    "/{lobby_id}/kick",
    response_model=LobbyKickResponse,
)
@inject
async def kick_lobby_user(
    lobby_id: str,
    req: LobbyKick,
    lobby_service: FromDishka[LobbyService],
    event_bus: FromDishka[EventBus],
    current_user: FromDishka[CurrentUser],
):
    await lobby_service.kick_participant(
        lobby_id, current_user.id, req.target_id
    )
    await event_bus.publish(
        UserKickedEvent(lobby_id=lobby_id, user_id=req.target_id)
    )

    return LobbyKickResponse(user_id=req.target_id)
