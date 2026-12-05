from abc import ABC
from typing import Literal

from pydantic import computed_field

from infrastructure.websocket.events.base_event import BaseEvent


class GameEvent(BaseEvent, ABC):
    topic: Literal["Game"] = "Game"

    @computed_field
    @property
    def event(self) -> str:
        return type(self).__name__
