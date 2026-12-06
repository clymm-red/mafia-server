from collections.abc import AsyncGenerator

from dishka import Scope, Provider, provide
from redis.asyncio import Redis
from botocore.client import BaseClient
from sqlalchemy.ext.asyncio import AsyncSession

from domain.ports import (
    EventBus,
    LLMClient,
    BotLLMClient,
    BotRepository,
    ObjectStorage,
    GameRepository,
    UserRepository,
    LobbyRepository,
    AvatarRepository,
    WebSocketNotifier,
    RoomTokenRepository,
)
from domain.config import JWTSettings
from infrastructure.factories import (
    S3ClientFactory,
    DBSessionFactory,
    RedisClientFactory,
)
from infrastructure.websocket import WebSocketManager
from infrastructure.environment import env
from infrastructure.s3.repositories import S3ObjectStorage
from infrastructure.redis.repositories import (
    RedisBotRepository,
    RedisGameRepository,
    RedisLobbyRepository,
    RedisRoomTokenRepository,
)
from infrastructure.websocket.event_bus import WebSocketEventBus
from infrastructure.database.repositories import (
    CompositeUserRepository,
    SqlAlchemyUserRepository,
    SqlAlchemyAvatarRepository,
)
from infrastructure.llm_client.deep_seek_client import DeepSeekClient
from infrastructure.websocket.game_event_handler import (
    GameWebSocketEventHandler,
)
from infrastructure.websocket.lobby_event_handler import (
    LobbyWebSocketEventHandler,
)
from infrastructure.websocket.lobby_expiry_listener import LobbyExpiryListener


class InfrastructureProvider(Provider):
    @provide(scope=Scope.APP)
    def jwt_settings(self) -> JWTSettings:
        return JWTSettings(
            secret_key=env.jwt.secret_key,
            algorithm=env.jwt.algorithm,
        )

    @provide(scope=Scope.APP)
    def websocket_manager(self) -> WebSocketManager:
        return WebSocketManager()

    @provide(scope=Scope.APP)
    def websocket_notifier(
        self, websocket_manager: WebSocketManager
    ) -> WebSocketNotifier:
        return websocket_manager

    @provide(scope=Scope.APP)
    def lobby_event_handler(
        self,
        websocket_manager: WebSocketManager,
        room_token_repository: RoomTokenRepository,
    ) -> LobbyWebSocketEventHandler:
        return LobbyWebSocketEventHandler(
            websocket_manager,
            room_token_repository,
        )

    @provide(scope=Scope.APP)
    def game_event_handler(
        self, websocket_manager: WebSocketManager
    ) -> GameWebSocketEventHandler:
        return GameWebSocketEventHandler(websocket_manager)

    @provide(scope=Scope.APP)
    def event_bus(
        self,
        lobby_event_handler: LobbyWebSocketEventHandler,
        game_event_handler: GameWebSocketEventHandler,
    ) -> EventBus:
        return WebSocketEventBus(lobby_event_handler, game_event_handler)

    @provide(scope=Scope.APP)
    def lobby_expiry_listener(
        self, redis: Redis, event_bus: EventBus
    ) -> LobbyExpiryListener:
        return LobbyExpiryListener(redis, event_bus)

    @provide(scope=Scope.APP)
    def deep_seek_client(self) -> DeepSeekClient:
        return DeepSeekClient()

    @provide(scope=Scope.APP)
    def llm_client_manager(self, client: DeepSeekClient) -> LLMClient:
        return client

    @provide(scope=Scope.APP)
    def bot_llm_client(self, client: DeepSeekClient) -> BotLLMClient:
        return client

    # F A C T O R I E S
    @provide(scope=Scope.APP)
    def redis_factory(self) -> RedisClientFactory:
        return RedisClientFactory()

    @provide(scope=Scope.APP)
    def s3_factory(self) -> S3ClientFactory:
        return S3ClientFactory()

    @provide(scope=Scope.APP)
    def s3_client(self, s3_factory: S3ClientFactory) -> BaseClient:
        return s3_factory.create_client()

    @provide(scope=Scope.APP)
    def db_session_factory(self) -> DBSessionFactory:
        return DBSessionFactory()

    # S E S S I O N S
    @provide(scope=Scope.REQUEST)
    async def db_session(
        self,
        db_session_factory: DBSessionFactory,
    ) -> AsyncGenerator[AsyncSession]:
        session = await db_session_factory.get_session()
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    @provide(scope=Scope.APP)
    async def redis_client(
        self, factory: RedisClientFactory
    ) -> AsyncGenerator[Redis]:
        client = await factory.create_client()
        try:
            yield client
        finally:
            await factory.close_client()

    # R E P O S I T O R I E S
    @provide(scope=Scope.APP)
    def sqlalchemy_user_repository(
        self, session_factory: DBSessionFactory
    ) -> SqlAlchemyUserRepository:
        return SqlAlchemyUserRepository(session_factory)

    @provide(scope=Scope.APP)
    def bot_repository(self, redis: Redis) -> BotRepository:
        return RedisBotRepository(redis)

    @provide(scope=Scope.APP)
    def user_repository(
        self,
        sqlalchemy_user_repository: SqlAlchemyUserRepository,
        bot_repository: BotRepository,
    ) -> UserRepository:
        return CompositeUserRepository(
            sqlalchemy_user_repository, bot_repository
        )

    @provide(scope=Scope.REQUEST)
    def avatar_repository(
        self,
        session_factory: DBSessionFactory,
        s3_repository: ObjectStorage,
    ) -> AvatarRepository:
        return SqlAlchemyAvatarRepository(session_factory, s3_repository)

    @provide(scope=Scope.APP)
    def game_repository(
        self, redis: Redis, user_repo: UserRepository
    ) -> GameRepository:
        return RedisGameRepository(redis, user_repo)

    @provide(scope=Scope.APP)
    def lobby_repository(
        self, redis: Redis, user_repo: UserRepository
    ) -> LobbyRepository:
        return RedisLobbyRepository(redis, user_repo)

    @provide(scope=Scope.APP)
    def room_token_repository(self, redis: Redis) -> RoomTokenRepository:
        return RedisRoomTokenRepository(redis)

    @provide(scope=Scope.APP)
    def s3_repository(self, s3_client: BaseClient) -> ObjectStorage:
        return S3ObjectStorage(s3_client)
