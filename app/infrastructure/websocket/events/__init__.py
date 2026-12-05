from .game import (
    VoteCast,
    GameEvent,
    TalkEnded,
    NightEnded,
    TalkStarted,
    VoteStarted,
    GameFinished,
    GameInfoSent,
    LynchSkipped,
    RoleReceived,
    StageChanged,
    GameStateSent,
    PlayerLynched,
    GameActionRequested,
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
    "GameActionRequested",
    "GameEvent",
    "GameFinished",
    "GameInfoSent",
    "GameStarted",
    "GameStateSent",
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
