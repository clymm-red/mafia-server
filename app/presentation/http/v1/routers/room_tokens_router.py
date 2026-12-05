from dishka import FromDishka
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from application.use_cases import IssueRoomTokenUseCase
from presentation.http.v1.requests import CurrentUser
from presentation.http.v1.responses import RoomTokenResponse


room_tokens_router = APIRouter(prefix="/rooms", tags=["rooms"])


@room_tokens_router.post(
    "/{room_id}/ws-token",
    response_model=RoomTokenResponse,
)
@inject
async def issue_room_token(
    room_id: str,
    use_case: FromDishka[IssueRoomTokenUseCase],
    current_user: FromDishka[CurrentUser],
) -> RoomTokenResponse:
    issued = await use_case.execute(room_id, current_user.id)

    return RoomTokenResponse(
        token=issued.token,
        expires_at=issued.expires_at,
    )
