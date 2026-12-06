from abc import ABC
from typing import Literal

from pydantic import computed_field

from domain.enums import EventSource
from infrastructure.websocket.messages.base_message import BaseMessage


class GameMessage(BaseMessage, ABC):
    topic: Literal["Game"] = "Game"
    source: EventSource = EventSource.SYSTEM

    @computed_field
    @property
    def event(self) -> str:
        return type(self).__name__.removesuffix("Message")
