from .base import BaseLobbyEvent
from .user_left import UserLeftEvent
from .user_joined import UserJoinedEvent
from .user_kicked import UserKickedEvent
from .game_started import GameStartedEvent
from .lobby_deleted import LobbyDeletedEvent
from .user_connected import UserConnectedEvent
from .user_disconnected import UserDisconnectedEvent


LobbyDomainEvent = (
    UserJoinedEvent
    | UserLeftEvent
    | UserKickedEvent
    | UserConnectedEvent
    | UserDisconnectedEvent
    | LobbyDeletedEvent
    | GameStartedEvent
)

__all__ = [
    "BaseLobbyEvent",
    "GameStartedEvent",
    "LobbyDeletedEvent",
    "LobbyDomainEvent",
    "UserConnectedEvent",
    "UserDisconnectedEvent",
    "UserJoinedEvent",
    "UserKickedEvent",
    "UserLeftEvent",
]
