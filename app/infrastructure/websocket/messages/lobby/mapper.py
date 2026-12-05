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
from infrastructure.websocket.messages.lobby import (
    LobbyMessage,
    UserLeftMessage,
    UserJoinedMessage,
    UserKickedMessage,
    GameStartedMessage,
    LobbyDeletedMessage,
    UserConnectedMessage,
    UserDisconnectedMessage,
)


def to_lobby_message(event: LobbyDomainEvent) -> LobbyMessage:
    """Преобразует доменное событие лобби в WebSocket-сообщение."""

    match event:
        case UserJoinedEvent():
            return UserJoinedMessage.create(
                id=event.user.id, name=event.user.username
            )
        case UserLeftEvent():
            return UserLeftMessage.create(
                id=event.user.id, name=event.user.username
            )
        case UserConnectedEvent():
            return UserConnectedMessage.create(
                id=event.user.id, name=event.user.username
            )
        case UserDisconnectedEvent():
            return UserDisconnectedMessage.create(
                id=event.user.id, name=event.user.username
            )
        case UserKickedEvent():
            return UserKickedMessage.create(user_id=event.user.id)
        case LobbyDeletedEvent():
            return LobbyDeletedMessage.create(id=event.lobby_id)
        case GameStartedEvent():
            return GameStartedMessage.create(text=event.text)
        case _ as unreachable:
            assert_never(unreachable)
