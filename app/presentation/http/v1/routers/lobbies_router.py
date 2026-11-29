from dishka import FromDishka
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from application.commands import LobbyCreateCommand
from application.services import LobbyService
from presentation.http.v1.requests import CurrentUser, LobbyCreate
from presentation.http.v1.responses import LobbyResponse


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
    lobby_command = LobbyCreateCommand(req.max_players, current_user.id)
    result = await lobby_service.create_lobby(lobby_command)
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


# @lobby_router.post("/{lobby_id}/join")
# @inject
# async def join_lobby(
#     lobby_id: str,
#     current_user: FromDishka[CurrentUser],
#     lobby_service: FromDishka[LobbyService],
# ):
#     command = LobbyJoinCommand(lobby_id, current_user.id)
#     try:
#         return await lobby_service.join_lobby(command)
#     except DomainException as e:
#         raise HTTPException(405, e.message)


# @lobby_router.post("/{lobby_id}/leave")
# @inject
# async def leave_lobby(
#     lobby_id: str,
#     current_user: FromDishka[CurrentUser],
#     lobby_service: FromDishka[LobbyService],
# ):
#     command = LobbyLeaveCommand(lobby_id=lobby_id, user_id=current_user.id)
#     try:
#         await lobby_service.leave_lobby(command)
#         return LobbyLeaveResponse(
#             status="OK",
#             message="User successfuly left the lobby",
#             lobby_id=lobby_id,
#         )
#     except DomainException as e:
#         raise HTTPException(405, e.message)
