from dishka import Scope, Provider, provide

from domain.ports import (
    EventBus,
    LLMClient,
    BotLLMClient,
    BotRepository,
    GameRepository,
    UserRepository,
    LobbyRepository,
    AvatarRepository,
    WebSocketNotifier,
    RoomTokenRepository,
)
from domain.config import JWTSettings
from domain.services import VoteConductorService, RoleDistributionService
from application.services import (
    BotService,
    JWTService,
    GameService,
    UserService,
    GameLockService,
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
    AddBotsToLobbyUseCase,
    GetCurrentUserUseCase,
    IssueRoomTokenUseCase,
    StartLobbyGameUseCase,
    UploadUserAvatarUseCase,
    AuthenticateRoomTokenUseCase,
)
from application.services.commentator_service import CommentatorService


class ApplicationProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def jwt_service(self, settings: JWTSettings) -> JWTService:
        return JWTService(settings)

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
    def game_lock_service(self) -> GameLockService:
        return GameLockService()

    @provide(scope=Scope.APP)
    def game_service(
        self,
        game_repo: GameRepository,
        lobby_repo: LobbyRepository,
        role_distribution: RoleDistributionService,
        room_token_repository: RoomTokenRepository,
        game_lock_service: GameLockService,
    ) -> GameService:
        return GameService(
            game_repo,
            lobby_repo,
            role_distribution,
            room_token_repository,
            game_lock_service,
        )

    @provide(scope=Scope.APP)
    def game_manager(
        self,
        game_service: GameService,
        websocket_manager: WebSocketNotifier,
        commentator_service: CommentatorService,
        bot_service: BotService,
        event_bus: EventBus,
        game_lock_service: GameLockService,
    ) -> GameManagerService:
        return GameManagerService(
            game_service,
            websocket_manager,
            commentator_service,
            event_bus,
            game_lock_service,
            bot_service,
        )

    @provide(scope=Scope.APP)
    def commentator_service(self, llm_client: LLMClient) -> CommentatorService:
        return CommentatorService(llm_client)

    @provide(scope=Scope.APP)
    def bot_service(self, llm_client: BotLLMClient) -> BotService:
        return BotService(llm_client)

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
    def add_bots_to_lobby_use_case(
        self,
        lobby_repo: LobbyRepository,
        bot_repo: BotRepository,
        event_bus: EventBus,
    ) -> AddBotsToLobbyUseCase:
        return AddBotsToLobbyUseCase(lobby_repo, bot_repo, event_bus)

    @provide(scope=Scope.REQUEST)
    def start_lobby_game_use_case(
        self,
        lobby_repo: LobbyRepository,
        game_service: GameService,
        game_manager: GameManagerService,
        websocket_manager: WebSocketNotifier,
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
        websocket_manager: WebSocketNotifier,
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
        websocket_manager: WebSocketNotifier,
        event_bus: EventBus,
    ) -> RoomWebSocketService:
        return RoomWebSocketService(
            websocket_manager,
            event_bus,
        )


class DomainProvider(Provider):
    @provide(scope=Scope.APP)
    def get_role_distribution_service(self) -> RoleDistributionService:
        return RoleDistributionService()

    @provide(scope=Scope.REQUEST)
    def get_vote_conductor_service(self) -> VoteConductorService:
        return VoteConductorService()
