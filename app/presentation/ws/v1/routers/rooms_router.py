from dishka import FromDishka, AsyncContainer
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.routing import APIRouter
from dishka.integrations.fastapi import inject

from application.services import RoomWebSocketService
from application.use_cases import GetCurrentUserUseCase
from infrastructure.logger import get_logger


rooms_router = APIRouter(prefix="/rooms", tags=["rooms"])
logger = get_logger(__name__, 10)


@rooms_router.websocket("/{room_id}")
@inject
async def room_websocket(
    room_id: str, websocket: WebSocket, container: FromDishka[AsyncContainer]
):
    logger.debug("room_websocket")
    token = _extract_token(websocket)

    current_user = None
    subscribed = False

    try:
        async with container() as request_container:
            get_current_user = await request_container.get(
                GetCurrentUserUseCase
            )
            current_user = await get_current_user.execute(token)

        async with container() as request_container:
            room_websocket_service = await request_container.get(
                RoomWebSocketService
            )
            subscribed = await room_websocket_service.subscribe_room_webscoket(
                room_id, current_user, websocket
            )

        if not subscribed:
            return

        await _wait_for_disconnect(websocket)
    except WebSocketDisconnect:
        username = current_user.username if current_user else ""
        logger.info(f"{username} разорвал соединение с комнатой {room_id}")
    finally:
        # Очистка должна выполняться при любом выходе (disconnect,
        # отмена задачи, исключение во время подписки), иначе
        # лобби/участники остаются в Redis.
        if subscribed and current_user is not None:
            try:
                async with container() as request_container:
                    room_service = await request_container.get(
                        RoomWebSocketService
                    )
                    await room_service.unsubscribe_room_webscoket(
                        room_id, current_user
                    )
            except Exception as e:
                logger.error(f"Error on unsubscribe: {e.args}")


def _extract_token(websocket: WebSocket):
    token = websocket.headers.get("authorization", "").removeprefix("Bearer ")

    if not token:
        token = websocket.query_params.get("authorization", "").removeprefix(
            "Bearer "
        )
    return token


async def _wait_for_disconnect(websocket: WebSocket) -> None:
    """
    WebSocket используется только для серверных событий.

    Цикл нужен, чтобы замечать разрыв соединения клиентом. Входящие
    сообщения игнорируются: все действия выполняются через HTTP.
    """
    while True:
        message = await websocket.receive()
        if message["type"] == "websocket.disconnect":
            return

        logger.debug(f"Ignoring inbound WS message: {message.get('text')}")
