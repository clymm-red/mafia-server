from .user_left import UserLeft
from .user_joined import UserJoined
from .user_kicked import UserKicked
from .game_started import GameStarted
from .lobby_deleted import LobbyDeleted
from .user_connected import UserConnected
from .user_disconnected import UserDisconnected


LobbyEvent = (
    UserJoined
    | UserLeft
    | UserKicked
    | UserConnected
    | UserDisconnected
    | LobbyDeleted
    | GameStarted
)

__all__ = [
    "GameStarted",
    "LobbyDeleted",
    "LobbyEvent",
    "UserConnected",
    "UserDisconnected",
    "UserJoined",
    "UserKicked",
    "UserLeft",
]
