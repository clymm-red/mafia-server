from .base_message import BaseMessage
from .base_payload import BasePayload
from .game.outgoing import (
    GameInfo,
    GameEvent,
    GameState,
    GameFinished,
    RoleReceived,
    StageChanged,
    GameActionRequest,
    OutgoingGameMessage,
)
from .lobby.outgoing import (
    UserLeft,
    UserJoined,
    UserKicked,
    GameStarted,
    LobbyDeleted,
    UserConnected,
    UserDisconnected,
    OutgoingLobbyMessage,
)


OutgoingMessage = OutgoingLobbyMessage | OutgoingGameMessage

__all__ = [
    "BaseMessage",
    "BasePayload",
    "GameActionRequest",
    "GameEvent",
    "GameFinished",
    "GameInfo",
    "GameStarted",
    "GameState",
    "RoleReceived",
    "StageChanged",
    "LobbyDeleted",
    "OutgoingGameMessage",
    "OutgoingLobbyMessage",
    "OutgoingMessage",
    "UserConnected",
    "UserDisconnected",
    "UserJoined",
    "UserKicked",
    "UserLeft",
]
