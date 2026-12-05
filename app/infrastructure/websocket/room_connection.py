import asyncio
from uuid import UUID
from collections.abc import Callable, Awaitable

from fastapi import WebSocket

from infrastructure.websocket.events import WebSocketEvent, GameActionRequested


class RoomConnection:
    send_state_message: Callable[[str, UUID], Awaitable[None]]
    last_action_request_event: GameActionRequested | None

    def __init__(
        self,
        websocket: WebSocket,
        event_queue: asyncio.Queue[WebSocketEvent],
    ):
        self.websocket = websocket
        self.event_queue = event_queue
        self.is_disconnected = False
        self.is_callback_set = False
        self.last_action_request_event = None
