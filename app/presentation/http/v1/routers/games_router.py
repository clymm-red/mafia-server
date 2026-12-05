from dishka import FromDishka
from fastapi import status
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from application.use_cases import (
    VoteUseCase,
    EndTalkUseCase,
    LeaveGameUseCase,
    RoleActionUseCase,
)
from presentation.http.v1.requests import (
    CurrentUser,
    RoomSession,
    GameTargetAction,
)


games_router = APIRouter(prefix="/games", tags=["games"])


@games_router.post(
    "/{game_id}/role-action",
    status_code=status.HTTP_204_NO_CONTENT,
)
@inject
async def role_action(
    game_id: str,
    req: GameTargetAction,
    use_case: FromDishka[RoleActionUseCase],
    current_user: FromDishka[CurrentUser],
    room_session: FromDishka[RoomSession],
) -> None:
    room_session.ensure_matches(current_user.id, game_id)
    await use_case.execute(game_id, current_user.id, req.target_id)


@games_router.post(
    "/{game_id}/vote",
    status_code=status.HTTP_204_NO_CONTENT,
)
@inject
async def vote(
    game_id: str,
    req: GameTargetAction,
    use_case: FromDishka[VoteUseCase],
    current_user: FromDishka[CurrentUser],
    room_session: FromDishka[RoomSession],
) -> None:
    room_session.ensure_matches(current_user.id, game_id)
    await use_case.execute(game_id, current_user.id, req.target_id)


@games_router.post(
    "/{game_id}/end-talk",
    status_code=status.HTTP_204_NO_CONTENT,
)
@inject
async def end_talk(
    game_id: str,
    use_case: FromDishka[EndTalkUseCase],
    current_user: FromDishka[CurrentUser],
    room_session: FromDishka[RoomSession],
) -> None:
    room_session.ensure_matches(current_user.id, game_id)
    await use_case.execute(game_id, current_user.id)


@games_router.post(
    "/{game_id}/leave",
    status_code=status.HTTP_204_NO_CONTENT,
)
@inject
async def leave_game(
    game_id: str,
    use_case: FromDishka[LeaveGameUseCase],
    current_user: FromDishka[CurrentUser],
) -> None:
    await use_case.execute(game_id, current_user.id)
