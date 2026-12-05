from dishka import Scope, Provider, provide
from fastapi import Request

from application.use_cases import GetCurrentUserUseCase
from presentation.http.v1.requests import CurrentUser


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
