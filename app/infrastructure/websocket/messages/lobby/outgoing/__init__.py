from .user_left import UserLeft
from .lobby_error import LobbyError
from .game_started import GameStarted
from .user_entered import UserEntered


OutgoingLobbyMessage = UserEntered | UserLeft | LobbyError | GameStarted

__all__ = [
    "GameStarted",
    "LobbyError",
    "OutgoingLobbyMessage",
    "UserEntered",
    "UserLeft",
]
