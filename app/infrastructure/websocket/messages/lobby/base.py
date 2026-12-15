from abc import ABC
from typing import Literal

from infrastructure.websocket.messages.base_message import BaseMessage


class LobbyMessage(BaseMessage, ABC):
    topic: Literal["Lobby"] = "Lobby"
