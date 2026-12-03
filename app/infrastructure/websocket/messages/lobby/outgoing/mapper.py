from typing import assert_never

from domain.events import (
    UserLeftEvent,
    UserJoinedEvent,
    UserKickedEvent,
    GameStartedEvent,
    LobbyDomainEvent,
    LobbyDeletedEvent,
    UserConnectedEvent,
    UserDisconnectedEvent,
)
from infrastructure.websocket.messages.lobby.outgoing import (
    UserLeft,
    UserJoined,
    UserKicked,
    GameStarted,
    LobbyDeleted,
    UserConnected,
    UserDisconnected,
    OutgoingLobbyMessage,
)


def to_outgoing_message(event: LobbyDomainEvent) -> OutgoingLobbyMessage:
    """Преобразует доменное событие лобби в WebSocket-сообщение."""

    match event:
        case UserJoinedEvent():
            return UserJoined.create(id=event.user_id, name=event.username)
        case UserLeftEvent():
            return UserLeft.create(id=event.user_id, name=event.username)
        case UserConnectedEvent():
            return UserConnected.create(id=event.user_id, name=event.username)
        case UserDisconnectedEvent():
            return UserDisconnected.create(
                id=event.user_id, name=event.username
            )
        case UserKickedEvent():
            return UserKicked.create(user_id=event.user_id)
        case LobbyDeletedEvent():
            return LobbyDeleted.create(id=event.lobby_id)
        case GameStartedEvent():
            return GameStarted.create(text=event.text)
        case _ as unreachable:
            assert_never(unreachable)
