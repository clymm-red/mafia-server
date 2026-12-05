from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from dishka import make_async_container
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dishka.integrations.fastapi import FastapiProvider, setup_dishka

from domain.ports import ObjectStorage
from application.providers import DomainProvider, ApplicationProvider
from infrastructure.logger import get_logger
from presentation.providers import AuthProvider
from infrastructure.providers import InfrastructureProvider
from infrastructure.websocket import WebSocketManager
from presentation.http.errors import register_error_handlers
from presentation.ws.v1.routers import rooms_router as ws_rooms_router
from presentation.http.v1.routers import (
    games_router,
    users_router,
    lobbies_router,
    room_tokens_router,
)
from infrastructure.factories.db_session_factory import DBSessionFactory
from infrastructure.websocket.lobby_expiry_listener import LobbyExpiryListener


logger = get_logger(__name__, 10)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None]:
    logger.debug("Mafia server started")
    db_session_factory = await container.get(DBSessionFactory)
    await db_session_factory.create_tables()

    s3_repository = await container.get(ObjectStorage)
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


register_error_handlers(app)

app.include_router(users_router)
app.include_router(games_router)
app.include_router(lobbies_router)
app.include_router(room_tokens_router)
app.include_router(ws_rooms_router)
