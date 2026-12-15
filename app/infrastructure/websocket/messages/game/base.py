from abc import ABC
from typing import Literal

from domain.enums import EventSource
from infrastructure.websocket.messages.base_message import BaseMessage


class GameMessage(BaseMessage, ABC):
    topic: Literal["Game"] = "Game"
    source: EventSource = EventSource.SYSTEM
