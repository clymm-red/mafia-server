from dishka import Scope, Provider, provide

from domain.ports import EventBus, RoomTokenRepository
from domain.services import RoleDistributionService
from application.services import (
    JWTService,
    GameService,
    UserService,
    SecurityService,
    GameManagerService,
    RoomWebSocketService,
)
from application.use_cases import (
    VoteUseCase,
    LoginUseCase,
    EndTalkUseCase,
    GetLobbyUseCase,
    JoinLobbyUseCase,
    LeaveGameUseCase,
    LeaveLobbyUseCase,
    RoleActionUseCase,
    CreateLobbyUseCase,
    GetUserRoomUseCase,
    RefreshTokenUseCase,
    RegisterUserUseCase,
    GetAllLobbiesUseCase,
    GetUserAvatarUseCase,
    KickLobbyUserUseCase,
    GetCurrentUserUseCase,
    IssueRoomTokenUseCase,
    StartLobbyGameUseCase,
    UploadUserAvatarUseCase,
    AuthenticateRoomTokenUseCase,
)
from infrastructure.websocket import WebSocketManager
from infrastructure.redis.repositories import GameRepository, LobbyRepository
from infrastructure.database.repositories import (
    UserRepository,
    AvatarRepository,
)
from application.services.commentator_service import CommentatorService
from infrastructure.llm_client.deep_seek_client import DeepSeekClient


class ApplicationProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def jwt_service(self) -> JWTService:
        return JWTService()

    @provide(scope=Scope.REQUEST)
    def login_use_case(
        self,
        user_repo: UserRepository,
        security_service: SecurityService,
    ) -> LoginUseCase:
        return LoginUseCase(user_repo, security_service)

    @provide(scope=Scope.REQUEST)
    def register_user_use_case(
        self,
        user_repo: UserRepository,
        security_service: SecurityService,
    ) -> RegisterUserUseCase:
        return RegisterUserUseCase(user_repo, security_service)

    @provide(scope=Scope.REQUEST)
    def refresh_token_use_case(
        self,
        jwt_service: JWTService,
        security_service: SecurityService,
    ) -> RefreshTokenUseCase:
        return RefreshTokenUseCase(jwt_service, security_service)

    @provide(scope=Scope.REQUEST)
    def get_current_user_use_case(
        self,
        jwt_service: JWTService,
        user_repo: UserRepository,
    ) -> GetCurrentUserUseCase:
        return GetCurrentUserUseCase(jwt_service, user_repo)

    @provide(scope=Scope.REQUEST)
    def issue_room_token_use_case(
        self,
        jwt_service: JWTService,
        room_token_repository: RoomTokenRepository,
        user_service: UserService,
    ) -> IssueRoomTokenUseCase:
        return IssueRoomTokenUseCase(
            jwt_service,
            room_token_repository,
            user_service,
        )

    @provide(scope=Scope.REQUEST)
    def authenticate_room_token_use_case(
        self,
        jwt_service: JWTService,
        room_token_repository: RoomTokenRepository,
        user_service: UserService,
    ) -> AuthenticateRoomTokenUseCase:
        return AuthenticateRoomTokenUseCase(
            jwt_service,
            room_token_repository,
            user_service,
        )

    @provide(scope=Scope.REQUEST)
    def get_user_room_use_case(
        self, user_service: UserService
    ) -> GetUserRoomUseCase:
        return GetUserRoomUseCase(user_service)

    @provide(scope=Scope.REQUEST)
    def get_user_avatar_use_case(
        self, avatar_repo: AvatarRepository
    ) -> GetUserAvatarUseCase:
        return GetUserAvatarUseCase(avatar_repo)

    @provide(scope=Scope.REQUEST)
    def upload_user_avatar_use_case(
        self, avatar_repo: AvatarRepository
    ) -> UploadUserAvatarUseCase:
        return UploadUserAvatarUseCase(avatar_repo)

    @provide(scope=Scope.APP)
    def game_service(
        self,
        game_repo: GameRepository,
        lobby_repo: LobbyRepository,
        role_distribution: RoleDistributionService,
        room_token_repository: RoomTokenRepository,
    ) -> GameService:
        return GameService(
            game_repo,
            lobby_repo,
            role_distribution,
            room_token_repository,
        )

    @provide(scope=Scope.APP)
    def game_manager(
        self,
        game_service: GameService,
        websocket_manager: WebSocketManager,
        commentator_service: CommentatorService,
        event_bus: EventBus,
    ) -> GameManagerService:
        return GameManagerService(
            game_service,
            websocket_manager,
            commentator_service,
            event_bus,
        )

    @provide(scope=Scope.APP)
    def commentator_service(
        self, llm_client: DeepSeekClient
    ) -> CommentatorService:
        return CommentatorService(llm_client)

    @provide(scope=Scope.REQUEST)
    def get_all_lobbies_use_case(
        self, lobby_repo: LobbyRepository
    ) -> GetAllLobbiesUseCase:
        return GetAllLobbiesUseCase(lobby_repo)

    @provide(scope=Scope.REQUEST)
    def create_lobby_use_case(
        self, lobby_repo: LobbyRepository
    ) -> CreateLobbyUseCase:
        return CreateLobbyUseCase(lobby_repo)

    @provide(scope=Scope.REQUEST)
    def get_lobby_use_case(
        self, lobby_repo: LobbyRepository
    ) -> GetLobbyUseCase:
        return GetLobbyUseCase(lobby_repo)

    @provide(scope=Scope.REQUEST)
    def join_lobby_use_case(
        self, lobby_repo: LobbyRepository, event_bus: EventBus
    ) -> JoinLobbyUseCase:
        return JoinLobbyUseCase(lobby_repo, event_bus)

    @provide(scope=Scope.REQUEST)
    def leave_lobby_use_case(
        self, lobby_repo: LobbyRepository, event_bus: EventBus
    ) -> LeaveLobbyUseCase:
        return LeaveLobbyUseCase(lobby_repo, event_bus)

    @provide(scope=Scope.REQUEST)
    def kick_lobby_user_use_case(
        self, lobby_repo: LobbyRepository, event_bus: EventBus
    ) -> KickLobbyUserUseCase:
        return KickLobbyUserUseCase(lobby_repo, event_bus)

    @provide(scope=Scope.REQUEST)
    def start_lobby_game_use_case(
        self,
        lobby_repo: LobbyRepository,
        game_service: GameService,
        game_manager: GameManagerService,
        websocket_manager: WebSocketManager,
    ) -> StartLobbyGameUseCase:
        return StartLobbyGameUseCase(
            lobby_repo,
            game_service,
            game_manager,
            websocket_manager,
        )

    @provide(scope=Scope.REQUEST)
    def role_action_use_case(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
    ) -> RoleActionUseCase:
        return RoleActionUseCase(game_service, game_manager)

    @provide(scope=Scope.REQUEST)
    def vote_use_case(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
    ) -> VoteUseCase:
        return VoteUseCase(game_service, game_manager)

    @provide(scope=Scope.REQUEST)
    def end_talk_use_case(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
    ) -> EndTalkUseCase:
        return EndTalkUseCase(game_service, game_manager)

    @provide(scope=Scope.REQUEST)
    def leave_game_use_case(
        self,
        game_service: GameService,
        game_manager: GameManagerService,
        websocket_manager: WebSocketManager,
    ) -> LeaveGameUseCase:
        return LeaveGameUseCase(game_service, game_manager, websocket_manager)

    @provide(scope=Scope.REQUEST)
    def user_service(
        self,
        user_repo: UserRepository,
        lobby_repo: LobbyRepository,
        game_repo: GameRepository,
    ) -> UserService:
        return UserService(user_repo, lobby_repo, game_repo)

    @provide(scope=Scope.REQUEST)
    def security_service(self, jwt_service: JWTService) -> SecurityService:
        return SecurityService(jwt_service)

    @provide(scope=Scope.REQUEST)
    def room_ws_service(
        self,
        websocket_manager: WebSocketManager,
        event_bus: EventBus,
    ) -> RoomWebSocketService:
        return RoomWebSocketService(
            websocket_manager,
            event_bus,
        )
