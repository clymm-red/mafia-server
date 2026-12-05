from .game import (
    GameInfo,
    VoteCast,
    GameEvent,
    GameState,
    TalkEnded,
    NightEnded,
    TalkStarted,
    VoteStarted,
    GameFinished,
    LynchSkipped,
    RoleReceived,
    StageChanged,
    PlayerLynched,
    GameActionRequest,
    VoteCandidatesAnnounced,
)
from .lobby import (
    UserLeft,
    LobbyEvent,
    UserJoined,
    UserKicked,
    GameStarted,
    LobbyDeleted,
    UserConnected,
    UserDisconnected,
)
from .base_event import BaseEvent
from .base_payload import BasePayload


WebSocketEvent = LobbyEvent | GameEvent

__all__ = [
    "BaseEvent",
    "BasePayload",
    "GameActionRequest",
    "GameEvent",
    "GameFinished",
    "GameInfo",
    "GameStarted",
    "GameState",
    "LobbyDeleted",
    "LobbyEvent",
    "LynchSkipped",
    "NightEnded",
    "PlayerLynched",
    "RoleReceived",
    "StageChanged",
    "TalkEnded",
    "TalkStarted",
    "UserConnected",
    "UserDisconnected",
    "UserJoined",
    "UserKicked",
    "UserLeft",
    "VoteCandidatesAnnounced",
    "VoteCast",
    "VoteStarted",
    "WebSocketEvent",
]
