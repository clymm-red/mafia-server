from uuid import UUID
from typing import Annotated

from dishka import FromDishka
from fastapi import (
    Cookie,
    Depends,
    Request,
    Response,
    UploadFile,
    status,
)
from fastapi.routing import APIRouter
from fastapi.security import OAuth2PasswordRequestForm
from dishka.integrations.fastapi import inject

from domain.ports import RoomTokenRepository
from domain.errors import (
    InvalidTokenError,
    MissingTokenError,
    InvalidAvatarError,
    AvatarNotFoundError,
    AvatarFileRequiredError,
)
from domain.logging import get_logger
from domain.entities import AvatarContent
from domain.exceptions import StorageException
from application.use_cases import (
    LoginUseCase,
    GetUserRoomUseCase,
    RefreshTokenUseCase,
    RegisterUserUseCase,
    GetUserAvatarUseCase,
    GetCurrentUserUseCase,
    UploadUserAvatarUseCase,
)
from presentation.http.v1.mappers import to_room_response
from presentation.http.v1.requests import UserCreate, CurrentUser
from presentation.http.v1.responses import (
    AccessToken,
    RoomResponse,
    UserResponse,
)
from presentation.http.v1.responses.user_response import avatar_url_for


logger = get_logger(__name__, 10)
users_router = APIRouter(prefix="/users", tags=["users"])


def set_refresh_token_to_cookie(response: Response, refresh_token: str) -> None:
    age_30days = 60 * 60 * 24 * 30

    response.set_cookie(
        key="refreshToken",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="strict",
        max_age=age_30days,
        path="/users/refresh",
    )

    response.set_cookie(
        key="hasToken",
        value="true",
        httponly=True,
        secure=False,
        samesite="strict",
        max_age=age_30days,
        path="/",
    )


def _avatar_response(request: Request, avatar: AvatarContent) -> Response:
    headers = {"Cache-Control": "public, max-age=300"}

    if avatar.updated_at is not None:
        etag = f'"{avatar.updated_at.isoformat()}"'
        headers["ETag"] = etag
        if request.headers.get("if-none-match") == etag:
            return Response(
                status_code=status.HTTP_304_NOT_MODIFIED, headers=headers
            )

    return Response(
        content=avatar.data,
        media_type=avatar.content_type,
        headers=headers,
    )


def delete_refresh_token_from_cookie(response: Response) -> None:
    response.delete_cookie(
        key="refreshToken",
        httponly=True,
        secure=False,
        samesite="strict",
        path="/users/refresh",
    )

    response.delete_cookie(
        key="hasToken",
        httponly=True,
        secure=False,
        samesite="strict",
        path="/",
    )


@users_router.post("/login", response_model=AccessToken)
@inject
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    use_case: FromDishka[LoginUseCase],
    response: Response,
) -> AccessToken:
    logger.debug("/login")
    token_pair = await use_case.execute(form_data.username, form_data.password)
    set_refresh_token_to_cookie(response, token_pair.refresh_token)

    return AccessToken(access_token=token_pair.access_token)


@users_router.post("/register", response_model=AccessToken)
@inject
async def register(
    request: UserCreate,
    use_case: FromDishka[RegisterUserUseCase],
    response: Response,
) -> AccessToken:
    result = await use_case.execute(
        request.username, request.email, request.password
    )
    set_refresh_token_to_cookie(response, result.tokens.refresh_token)

    return AccessToken(access_token=result.tokens.access_token)


@users_router.post("/refresh", response_model=AccessToken)
@inject
async def refresh(
    use_case: FromDishka[RefreshTokenUseCase],
    response: Response,
    refresh_token: str | None = Cookie(default=None, alias="refreshToken"),
) -> AccessToken:
    if refresh_token is None:
        raise MissingTokenError()

    result = await use_case.execute(refresh_token)
    set_refresh_token_to_cookie(response, result.refresh_token)

    return AccessToken(access_token=result.access_token)


@users_router.post("/logout")
@inject
async def logout(
    request: Request,
    response: Response,
    get_current_user: FromDishka[GetCurrentUserUseCase],
    room_token_repository: FromDishka[RoomTokenRepository],
) -> dict[str, str]:
    token = request.headers.get("authorization", "").removeprefix("Bearer ")
    if token:
        try:
            user = await get_current_user.execute(token)
        except InvalidTokenError:
            pass
        else:
            await room_token_repository.delete(user.id)

    delete_refresh_token_from_cookie(response)

    return {"detail": "Logged out"}


@users_router.get("/room")
@inject
async def get_current_room(
    current_user: FromDishka[CurrentUser],
    use_case: FromDishka[GetUserRoomUseCase],
) -> RoomResponse | None:
    room = await use_case.execute(current_user.id)
    return to_room_response(room) if room is not None else None


@users_router.get("/me")
@inject
async def get_me(
    user: FromDishka[CurrentUser],
) -> UserResponse:
    return UserResponse(
        id=user.id,
        name=user.username,
        email=user.email,
        avatar_url=avatar_url_for(user.id),
    )


@users_router.get("/{user_id}/avatar")
@inject
async def get_user_avatar(
    user_id: UUID,
    request: Request,
    use_case: FromDishka[GetUserAvatarUseCase],
) -> Response:
    avatar = await use_case.execute(user_id)
    if not avatar:
        raise AvatarNotFoundError(user_id=str(user_id))
    return _avatar_response(request, avatar)


@users_router.get("/avatar")
@inject
async def get_avatar(
    request: Request,
    current_user: FromDishka[CurrentUser],
    use_case: FromDishka[GetUserAvatarUseCase],
) -> Response:
    avatar = await use_case.execute(current_user.id)
    if not avatar:
        raise AvatarNotFoundError(user_id=str(current_user.id))
    return _avatar_response(request, avatar)


@users_router.post("/avatar")
@inject
async def set_avatar(
    file: UploadFile,
    request: Request,
    current_user: FromDishka[CurrentUser],
    upload_use_case: FromDishka[UploadUserAvatarUseCase],
    get_use_case: FromDishka[GetUserAvatarUseCase],
) -> Response:
    if not file or not file.filename:
        raise AvatarFileRequiredError()

    try:
        data = await file.read()
    except OSError as e:
        raise StorageException("Не удалось прочитать файл") from e

    try:
        success = await upload_use_case.execute(
            current_user.id,
            data,
            file.filename,
            file.content_type,
        )
    except ValueError as e:
        raise InvalidAvatarError() from e

    if not success:
        raise StorageException("Не удалось загрузить аватарку")

    avatar = await get_use_case.execute(current_user.id)

    if not avatar:
        raise StorageException("Не удалось загрузить аватарку")

    return _avatar_response(request, avatar)
