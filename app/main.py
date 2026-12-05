from contextlib import asynccontextmanager

from dishka import make_async_container
from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dishka.integrations.fastapi import FastapiProvider, setup_dishka

from domain.providers import DomainProvider
from domain.exceptions import (
    AppException,
    RepoException,
    TokenException,
    DomainException,
    ValidationException,
    RoomNotFoundException,
    LobbyNotReadyException,
    NotLobbyAdminException,
    PlayerDisabledException,
    PlayerChosenTwiceException,
    UserAlreadyExistsException,
    VotedUntargetableException,
    InvalidCredentialsException,
    UnexpectedGameStageException,
    VotedDisabledTargetException,
    CannotKickLobbyAdminException,
    GameParticipantNotFoundException,
    LobbyParticipantNotFoundException,
)
from application.providers import ApplicationProvider
from infrastructure.logger import get_logger
from presentation.providers import AuthProvider
from infrastructure.providers import InfrastructureProvider
from infrastructure.websocket import WebSocketManager
from presentation.ws.v1.routers import rooms_router
from presentation.http.v1.routers import (
    games_router,
    users_router,
    lobbies_router,
)
from infrastructure.s3.repositories import S3Repository
from infrastructure.factories.db_session_factory import DBSessionFactory
from infrastructure.websocket.lobby_expiry_listener import LobbyExpiryListener


logger = get_logger(__name__, 10)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.debug("Mafia server started")
    db_session_factory = await container.get(DBSessionFactory)
    await db_session_factory.create_tables()

    s3_repository = await container.get(S3Repository)
    try:
        await s3_repository.ensure_bucket()
    except Exception as e:
        logger.error(f"Failed to ensure S3 bucket: {e}")

    lobby_expiry_listener: LobbyExpiryListener | None = None
    try:
        lobby_expiry_listener = await container.get(LobbyExpiryListener)
        await lobby_expiry_listener.start()
    except Exception as e:
        logger.error(f"Failed to start lobby expiry listener: {e}")

    yield

    if lobby_expiry_listener is not None:
        try:
            await lobby_expiry_listener.stop()
        except Exception as e:
            logger.error(f"Failed to stop lobby expiry listener: {e}")

    try:
        websocket_manager = await container.get(WebSocketManager)
        await websocket_manager.close_all(reason="Сервер остановлен")
    except Exception as e:
        logger.error(f"Failed to close websocket connections: {e}")

    logger.debug("Mafia server shut down")


app = FastAPI(lifespan=lifespan)

container = make_async_container(
    FastapiProvider(),
    InfrastructureProvider(),
    DomainProvider(),
    ApplicationProvider(),
    AuthProvider(),
)
setup_dishka(container, app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(TokenException)
def token_exception_handler(_: Request, exc: TokenException):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "expectedTokenType": exc.expected_token,
            "detail": exc.message,
        },
    )


@app.exception_handler(InvalidCredentialsException)
def invalid_credentials_exception_handler(
    _: Request, exc: InvalidCredentialsException
):
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={"detail": exc.message},
    )


@app.exception_handler(UserAlreadyExistsException)
def user_already_exists_exception_handler(
    _: Request, exc: UserAlreadyExistsException
):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": exc.message},
    )


@app.exception_handler(RepoException)
def repo_exception_handler(_: Request, exc: RepoException):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": exc.message,
            "context_id": exc.context_id,
            "user_id": exc.user_id,
        },
    )


DOMAIN_EXCEPTION_STATUS_CODES: tuple[tuple[type[DomainException], int], ...] = (
    (RoomNotFoundException, status.HTTP_404_NOT_FOUND),
    (GameParticipantNotFoundException, status.HTTP_404_NOT_FOUND),
    (NotLobbyAdminException, status.HTTP_403_FORBIDDEN),
    (PlayerDisabledException, status.HTTP_403_FORBIDDEN),
    (CannotKickLobbyAdminException, status.HTTP_400_BAD_REQUEST),
    (LobbyParticipantNotFoundException, status.HTTP_404_NOT_FOUND),
    (LobbyNotReadyException, status.HTTP_409_CONFLICT),
    (UnexpectedGameStageException, status.HTTP_409_CONFLICT),
    (VotedDisabledTargetException, status.HTTP_409_CONFLICT),
    (VotedUntargetableException, status.HTTP_409_CONFLICT),
    (PlayerChosenTwiceException, status.HTTP_409_CONFLICT),
)


@app.exception_handler(DomainException)
def domain_exception_handler(_: Request, exc: DomainException):
    status_code = next(
        (
            code
            for exception_type, code in DOMAIN_EXCEPTION_STATUS_CODES
            if isinstance(exc, exception_type)
        ),
        None,
    )
    if status_code is None:
        status_code = status.HTTP_409_CONFLICT
    return JSONResponse(
        status_code=status_code,
        content={"detail": exc.message},
    )


@app.exception_handler(ValidationException)
def validation_exception_handler(_: Request, exc: ValidationException):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": exc.message, "field": exc.field},
    )


@app.exception_handler(AppException)
def app_exception_handler(_: Request, exc: AppException):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": exc.message},
    )


app.include_router(users_router)
app.include_router(games_router)
app.include_router(lobbies_router)
app.include_router(rooms_router)
