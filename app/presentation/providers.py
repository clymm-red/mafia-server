from dishka import Scope, Provider, provide
from fastapi import Request

from domain.errors import RoomSessionInvalidError
from application.use_cases import (
    GetCurrentUserUseCase,
    AuthenticateRoomTokenUseCase,
)
from presentation.http.v1.requests import CurrentUser, RoomSession


class AuthProvider(Provider):
    @provide(scope=Scope.REQUEST)
    async def get_current_user(
        self,
        request: Request,
        use_case: GetCurrentUserUseCase,
    ) -> CurrentUser:
        token = request.headers.get("authorization", "").removeprefix("Bearer ")
        user = await use_case.execute(token)
        return CurrentUser(
            id=user.id,
            username=user.username,
            email=user.email,
        )

    @provide(scope=Scope.REQUEST)
    async def get_room_session(
        self,
        request: Request,
        current_user: CurrentUser,
        use_case: AuthenticateRoomTokenUseCase,
    ) -> RoomSession:
        token = request.headers.get("x-room-token", "")
        if not token:
            raise RoomSessionInvalidError()

        session = await use_case.execute(token)
        if session.user_id != current_user.id:
            raise RoomSessionInvalidError()

        return RoomSession(
            user_id=session.user_id,
            room_id=session.room_id,
            jti=session.jti,
        )
