from .user_left import UserLeft
from .lobby_error import LobbyError
from .user_joined import UserJoined
from .user_kicked import UserKicked
from .game_started import GameStarted
from .lobby_deleted import LobbyDeleted
from .user_connected import UserConnected
from .user_disconnected import UserDisconnected


OutgoingLobbyMessage = (
    UserJoined
    | UserLeft
    | UserKicked
    | UserConnected
    | UserDisconnected
    | LobbyDeleted
    | LobbyError
    | GameStarted
)

__all__ = [
    "GameStarted",
    "LobbyDeleted",
    "LobbyError",
    "OutgoingLobbyMessage",
    "UserConnected",
    "UserDisconnected",
    "UserJoined",
    "UserKicked",
    "UserLeft",
]
