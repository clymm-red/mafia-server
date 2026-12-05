from dishka import FromDishka, AsyncContainer
from fastapi import WebSocket, WebSocketDisconnect
from fastapi.routing import APIRouter
from starlette.websockets import WebSocketState
from dishka.integrations.fastapi import inject

from domain.errors import (
    RoomAccessDeniedError,
    RoomSessionInvalidError,
    RoomSessionReplacedError,
)
from domain.logging import get_logger
from application.dto import RoomSessionDTO
from application.services import RoomWebSocketService
from application.use_cases import AuthenticateRoomTokenUseCase


rooms_router = APIRouter(prefix="/rooms", tags=["rooms"])
logger = get_logger(__name__, 10)

ROOM_TOKEN_SUBPROTOCOL = "room-token"

WS_UNAUTHORIZED = 4401
WS_NOT_A_MEMBER = 4403


@rooms_router.websocket("/{room_id}")
@inject
async def room_websocket(
    room_id: str, websocket: WebSocket, container: FromDishka[AsyncContainer]
) -> None:
    logger.debug("room_websocket")
    token, uses_subprotocol = _extract_room_token(websocket)

    session: RoomSessionDTO | None = None
    subscribed = False

    try:
        if not token:
            await _reject(
                websocket,
                WS_UNAUTHORIZED,
                "Токен комнаты отсутствует",
            )
            return

        async with container() as request_container:
            authenticate = await request_container.get(
                AuthenticateRoomTokenUseCase
            )
            session = await authenticate.execute(
                token, expected_room_id=room_id
            )

        async with container() as request_container:
            room_websocket_service = await request_container.get(
                RoomWebSocketService
            )
            # Соединение считается подписанным до рассылки UserConnected:
            # если публикация события упадёт, finally всё равно уберёт
            # запись из менеджера.
            subscribed = True
            await room_websocket_service.subscribe_room_webscoket(
                room_id,
                session,
                websocket,
                subprotocol=ROOM_TOKEN_SUBPROTOCOL
                if uses_subprotocol
                else None,
            )

        await _wait_for_disconnect(websocket)
    except WebSocketDisconnect:
        username = session.username if session else ""
        logger.info(f"{username} разорвал соединение с комнатой {room_id}")
    except RoomAccessDeniedError:
        logger.warning(f"User не состоит в комнате {room_id}")
        await _reject(
            websocket,
            WS_NOT_A_MEMBER,
            "Пользователь не состоит в этой комнате",
        )
    except (RoomSessionInvalidError, RoomSessionReplacedError):
        logger.warning(f"Невалидная room-сессия для комнаты {room_id}")
        await _reject(
            websocket,
            WS_UNAUTHORIZED,
            "Недействительный токен комнаты",
        )
    finally:
        # Очистка должна выполняться при любом выходе (disconnect,
        # отмена задачи, исключение во время подписки), иначе
        # лобби/участники остаются в Redis.
        if subscribed and session is not None:
            try:
                async with container() as request_container:
                    room_service = await request_container.get(
                        RoomWebSocketService
                    )
                    await room_service.unsubscribe_room_webscoket(
                        room_id, session, websocket
                    )
            except Exception as e:
                logger.error(f"Error on unsubscribe: {e.args}")


def _extract_room_token(websocket: WebSocket) -> tuple[str, bool]:
    """Достаёт room-токен из subprotocol или заголовка ``X-Room-Token``.

    Браузерный клиент передаёт токен как
    ``new WebSocket(url, ["room-token", token])``. Заголовок оставлен для
    не-браузерных клиентов и тестов.
    """
    subprotocols: list[str] = websocket.scope.get("subprotocols") or []
    if ROOM_TOKEN_SUBPROTOCOL in subprotocols:
        index = subprotocols.index(ROOM_TOKEN_SUBPROTOCOL)
        if index + 1 < len(subprotocols):
            return subprotocols[index + 1], True

    token = websocket.headers.get("x-room-token", "")
    return token, False


async def _reject(websocket: WebSocket, code: int, reason: str) -> None:
    """Принимает соединение и сразу закрывает его с нужным кодом.

    Если закрывать до ``accept()``, браузер увидит HTTP 403/1006 и не сможет
    отличить отсутствие токена от вытеснения или отсутствия членства.
    """
    try:
        if websocket.client_state == WebSocketState.CONNECTING:
            await websocket.accept()
        await websocket.close(code=code, reason=reason)
    except Exception as e:
        logger.debug(f"Не удалось отклонить WebSocket: {e}")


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
