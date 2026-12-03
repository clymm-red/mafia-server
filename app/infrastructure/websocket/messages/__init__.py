from .base_message import BaseMessage
from .base_payload import BasePayload
from .game.incoming import (
    Vote,
    Leave,
    EndTalk,
    RoleAction,
    VotePayload,
    LeavePayload,
    EndTalkPayload,
    RoleActionPayload,
    GameMessageAdapter,
    IncomingGameMessage,
)
from .game.outgoing import (
    GameInfo,
    GameError,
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
    LobbyError,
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
    "GameError",
    "GameEvent",
    "GameFinished",
    "GameInfo",
    "GameMessageAdapter",
    "GameStarted",
    "GameState",
    "RoleReceived",
    "StageChanged",
    "EndTalk",
    "EndTalkPayload",
    "IncomingGameMessage",
    "Leave",
    "LeavePayload",
    "RoleAction",
    "RoleActionPayload",
    "Vote",
    "VotePayload",
    "LobbyDeleted",
    "LobbyError",
    "OutgoingGameMessage",
    "OutgoingLobbyMessage",
    "OutgoingMessage",
    "UserConnected",
    "UserDisconnected",
    "UserJoined",
    "UserKicked",
    "UserLeft",
]
