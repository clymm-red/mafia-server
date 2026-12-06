from dishka import FromDishka
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from domain.value_objects import RoleSet
from application.use_cases import (
    GetLobbyUseCase,
    JoinLobbyUseCase,
    LeaveLobbyUseCase,
    CreateLobbyUseCase,
    GetAllLobbiesUseCase,
    KickLobbyUserUseCase,
    AddBotsToLobbyUseCase,
    StartLobbyGameUseCase,
)
from presentation.http.v1.mappers import to_lobby_response
from presentation.http.v1.requests import (
    LobbyKick,
    LobbyStart,
    CurrentUser,
    LobbyCreate,
    LobbyAddBots,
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
    use_case: FromDishka[GetAllLobbiesUseCase],
) -> list[LobbyResponse]:
    lobbies = await use_case.execute()
    return [to_lobby_response(lobby) for lobby in lobbies]


@lobbies_router.post(
    "/",
    response_model=LobbyResponse,
)
@inject
async def create_lobby(
    req: LobbyCreate,
    use_case: FromDishka[CreateLobbyUseCase],
    current_user: FromDishka[CurrentUser],
) -> LobbyResponse:
    lobby = await use_case.execute(req.max_players, current_user.id)
    return to_lobby_response(lobby)


@lobbies_router.get(
    "/{lobby_id}",
    response_model=LobbyResponse,
)
@inject
async def get_lobby_by_id(
    lobby_id: str,
    use_case: FromDishka[GetLobbyUseCase],
    _: FromDishka[CurrentUser],
) -> LobbyResponse:
    lobby = await use_case.execute(lobby_id)
    return to_lobby_response(lobby)


@lobbies_router.post(
    "/{lobby_id}/join",
    response_model=LobbyResponse,
)
@inject
async def join_lobby(
    lobby_id: str,
    use_case: FromDishka[JoinLobbyUseCase],
    current_user: FromDishka[CurrentUser],
) -> LobbyResponse:
    result = await use_case.execute(
        lobby_id, current_user.id, current_user.username
    )
    return to_lobby_response(result.lobby)


@lobbies_router.post(
    "/{lobby_id}/leave",
    response_model=LobbyLeaveResponse,
)
@inject
async def leave_lobby(
    lobby_id: str,
    use_case: FromDishka[LeaveLobbyUseCase],
    current_user: FromDishka[CurrentUser],
) -> LobbyLeaveResponse:
    await use_case.execute(lobby_id, current_user.id, current_user.username)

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
    use_case: FromDishka[StartLobbyGameUseCase],
    current_user: FromDishka[CurrentUser],
) -> LobbyStartResponse:
    result = await use_case.execute(
        lobby_id, current_user.id, RoleSet(req.role_set)
    )

    return LobbyStartResponse(game_id=result.game_id)


@lobbies_router.post(
    "/{lobby_id}/kick",
    response_model=LobbyKickResponse,
)
@inject
async def kick_lobby_user(
    lobby_id: str,
    req: LobbyKick,
    use_case: FromDishka[KickLobbyUserUseCase],
    current_user: FromDishka[CurrentUser],
) -> LobbyKickResponse:
    await use_case.execute(lobby_id, current_user.id, req.target_id)

    return LobbyKickResponse(user_id=req.target_id)


@lobbies_router.post(
    "/{lobby_id}/bots",
    response_model=LobbyResponse,
)
@inject
async def add_bots_to_lobby(
    lobby_id: str,
    req: LobbyAddBots,
    use_case: FromDishka[AddBotsToLobbyUseCase],
    current_user: FromDishka[CurrentUser],
) -> LobbyResponse:
    lobby = await use_case.execute(lobby_id, current_user.id, req.count)
    return to_lobby_response(lobby)
