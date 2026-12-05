from uuid import UUID

from infrastructure.websocket.events.base_payload import BasePayload


class GameTextPayload(BasePayload):
    """Общая часть payload'а текстовых игровых событий"""

    text: str


class GamePlayerRefPayload(BasePayload):
    """Краткая ссылка на игрока в payload'е события"""

    id: UUID
    name: str
