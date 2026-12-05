from abc import ABC
from typing import Literal

from pydantic import computed_field

from infrastructure.websocket.messages.base_message import BaseMessage


class LobbyMessage(BaseMessage, ABC):
    topic: Literal["Lobby"] = "Lobby"

    @computed_field
    @property
    def event(self) -> str:
        return type(self).__name__.removesuffix("Message")
