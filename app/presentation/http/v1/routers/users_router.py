from uuid import UUID
from typing import Annotated

from dishka import FromDishka
from fastapi import (
    Cookie,
    Depends,
    Request,
    Response,
    UploadFile,
    HTTPException,
    status,
)
from sqlalchemy.exc import DatabaseError
from fastapi.routing import APIRouter
from fastapi.security import OAuth2PasswordRequestForm
from dishka.integrations.fastapi import inject

from application.dto import AvatarFile
from application.services import (
    UserService,
    SecurityService,
)
from application.use_cases import (
    GetUserAvatarUseCase,
    UploadUserAvatarUseCase,
)
from infrastructure.logger import get_logger
from presentation.http.v1.requests import UserCreate, CurrentUser
from presentation.http.v1.responses import (
    AccessToken,
    RoomResponse,
    UserResponse,
)
from presentation.http.v1.responses.user_response import avatar_url_for


logger = get_logger(__name__, 10)
users_router = APIRouter(prefix="/users", tags=["users"])


def set_refresh_token_to_cookie(response: Response, refresh_token: str):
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


def _avatar_response(request: Request, avatar: AvatarFile) -> Response:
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


def delete_refresh_token_from_cookie(response: Response):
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
    security_service: FromDishka[SecurityService],
    response: Response,
):
    logger.debug("/login")
    try:
        token_pair = await security_service.login(
            form_data.username, form_data.password
        )
        set_refresh_token_to_cookie(response, token_pair.refresh_token)

        return {"accessToken": token_pair.access_token}
    except Exception as e:
        raise HTTPException(400, e.args)


@users_router.post("/register", response_model=AccessToken)
@inject
async def register(
    request: UserCreate,
    security_service: FromDishka[SecurityService],
    response: Response,
):
    try:
        result = await security_service.register_user(
            request.username, request.email, request.password
        )
        set_refresh_token_to_cookie(response, result.refresh_token)

        return {"accessToken": result.access_token}
    except DatabaseError:
        raise HTTPException(405, "Username already exists")


@users_router.post("/refresh", response_model=AccessToken)
@inject
async def refresh(
    security_service: FromDishka[SecurityService],
    response: Response,
    refresh_token: str | None = Cookie(default=None, alias="refreshToken"),
):
    if refresh_token is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "No refresh token")

    try:
        result = await security_service.refresh_token(refresh_token)
        set_refresh_token_to_cookie(response, result.refresh_token)

        return {"accessToken": result.access_token}
    except ValueError as e:
        raise HTTPException(491, e.args)


@users_router.post("/logout")
async def logout(
    response: Response,
):
    delete_refresh_token_from_cookie(response)

    return {"detail": "Logged out"}


@users_router.get("/room")
@inject
async def get_current_room(
    current_user: FromDishka[CurrentUser],
    user_service: FromDishka[UserService],
) -> RoomResponse | None:
    return await user_service.get_user_joined_room(current_user.id)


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
):
    avatar = await use_case.execute(user_id)
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Avatar not found"
        )
    return _avatar_response(request, avatar)


@users_router.get("/avatar")
@inject
async def get_avatar(
    request: Request,
    current_user: FromDishka[CurrentUser],
    use_case: FromDishka[GetUserAvatarUseCase],
):
    avatar = await use_case.execute(current_user.id)
    if not avatar:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Avatar not found"
        )
    return _avatar_response(request, avatar)


@users_router.post("/avatar")
@inject
async def set_avatar(
    file: UploadFile,
    request: Request,
    current_user: FromDishka[CurrentUser],
    upload_use_case: FromDishka[UploadUserAvatarUseCase],
    get_use_case: FromDishka[GetUserAvatarUseCase],
):
    if not file or not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="No file provided"
        )

    try:
        success = await upload_use_case.execute(current_user.id, file)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload avatar",
            )

        avatar = await get_use_case.execute(current_user.id)

        if not avatar:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload avatar",
            )

        return _avatar_response(request, avatar)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)
        )
    except Exception as e:
        logger.exception(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}",
        )
