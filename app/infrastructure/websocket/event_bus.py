from domain.ports import EventBus
from domain.events import (
    DomainEvent,
    UserLeftEvent,
    VoteCastEvent,
    TalkEndedEvent,
    NightEndedEvent,
    UserJoinedEvent,
    UserKickedEvent,
    GameStartedEvent,
    TalkStartedEvent,
    VoteStartedEvent,
    GameFinishedEvent,
    LobbyDeletedEvent,
    LynchSkippedEvent,
    RoleReceivedEvent,
    StageChangedEvent,
    GameStateSentEvent,
    PlayerLynchedEvent,
    RoleTurnEndedEvent,
    UserConnectedEvent,
    RoleTurnStartedEvent,
    UserDisconnectedEvent,
    GameActionRequestedEvent,
    RoleActionResultSentEvent,
    VoteCandidatesAnnouncedEvent,
)
from infrastructure.logger import get_logger
from infrastructure.exceptions import WebSocketException
from infrastructure.websocket.game_event_handler import (
    GameWebSocketEventHandler,
)
from infrastructure.websocket.lobby_event_handler import (
    LobbyWebSocketEventHandler,
)


logger = get_logger(f"{__name__}.WebSocketEventBus")


class WebSocketEventBus(EventBus):
    """Маршрутизирует доменные события в WebSocket-обработчики."""

    def __init__(
        self,
        lobby_event_handler: LobbyWebSocketEventHandler,
        game_event_handler: GameWebSocketEventHandler,
    ):
        self._lobby_event_handler = lobby_event_handler
        self._game_event_handler = game_event_handler

    async def publish(self, event: DomainEvent) -> None:
        match event:
            case (
                UserJoinedEvent()
                | UserLeftEvent()
                | UserKickedEvent()
                | UserConnectedEvent()
                | UserDisconnectedEvent()
                | LobbyDeletedEvent()
                | GameStartedEvent()
            ):
                await self._lobby_event_handler.handle(event)
            case (
                GameFinishedEvent()
                | TalkStartedEvent()
                | TalkEndedEvent()
                | GameActionRequestedEvent()
                | RoleTurnStartedEvent()
                | RoleTurnEndedEvent()
                | RoleActionResultSentEvent()
                | NightEndedEvent()
                | VoteStartedEvent()
                | VoteCastEvent()
                | VoteCandidatesAnnouncedEvent()
                | LynchSkippedEvent()
                | PlayerLynchedEvent()
                | RoleReceivedEvent()
                | StageChangedEvent()
                | GameStateSentEvent()
            ):
                await self._game_event_handler.handle(event)
            case _ as unknown:
                logger.error(
                    f"Нет обработчика для события {type(unknown).__name__}"
                )
                raise WebSocketException(
                    f"Нет обработчика для события {type(unknown).__name__}"
                )
