from uuid import UUID

from dishka import FromDishka
from fastapi import HTTPException

from domain.entities import Game, Lobby
from domain.value_objects import RoleSet
from infrastructure.logger import get_logger
from infrastructure.websocket import WebSocketManager
from application.services.game_service import GameService
from infrastructure.redis.repositories import (
    LobbyRepository,
)
from application.services.game_manager_service import GameManagerService
from presentation.http.v1.responses.user_response import UserResponse
from presentation.http.v1.responses.lobby_response import (
    LobbyResponse,
)


logger = get_logger(f"{__name__}.LobbyService")


class LobbyService:
    def __init__(
        self,
        repository: FromDishka[LobbyRepository],
        game_service: FromDishka[GameService],
        game_manager: FromDishka[GameManagerService],
        websocket_manager: FromDishka[WebSocketManager],
    ):
        self._lobby_repository = repository
        self._game_service = game_service
        self._game_manager = game_manager
        self._websocket_manager = websocket_manager

    async def create_lobby(self, max_players: int, admin_id: UUID):
        lobby = await self._lobby_repository.create_lobby(admin_id, max_players)

        logger.info(f"User {lobby.admin.id} подключен к лобби {lobby.id}")

        return self._to_response(lobby)

    # async def join_lobby(self, lobby_id: str, user_id: int):
    async def join_lobby(
        self, lobby_id: str, user_id: UUID
    ) -> tuple[LobbyResponse, bool]:
        updated_lobby, was_added = await self._lobby_repository.add_participant(
            lobby_id, user_id
        )
        logger.info(f"User {user_id} подключен к лобби {lobby_id}")
        return self._to_response(updated_lobby), was_added

    async def get_all(self) -> list[LobbyResponse]:
        lobbies = await self._lobby_repository.get_all()
        responses: list[LobbyResponse] = []
        logger.debug(len(lobbies))
        for lobby in lobbies:
            if lobby is None:
                continue

            responses.append(self._to_response(lobby))

        return responses

    async def get_lobby(self, lobby_id: str):
        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        logger.debug("LobbyService.get_lobby")
        if lobby:
            return self._to_response(lobby)
        else:
            raise HTTPException(404, "Lobby not found")

    async def leave_lobby(self, user_id: UUID, lobby_id: str) -> bool:
        """
        Удаляет пользователя из лобби.

        Returns:
            bool: True, если вместе с админом было удалено всё лобби
        """
        logger.debug("leave_lobby")

        return await self._lobby_repository.remove_participant(
            lobby_id, user_id
        )

    async def kick_participant(
        self, lobby_id: str, admin_id: UUID, target_id: UUID
    ) -> None:
        """
        Удаляет участника из лобби по решению админа.

        Raises:
            HTTPException: лобби не найдено, кикает не админ, target не
                является участником или target — сам админ
        """
        logger.debug("kick_participant")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if not lobby:
            raise HTTPException(404, "Lobby not found")

        if lobby.admin.id != admin_id:
            raise HTTPException(403, "Только создатель лобби может кикать")

        if target_id == lobby.admin.id:
            raise HTTPException(400, "Нельзя кикнуть создателя лобби")

        if not any(
            participant.id == target_id for participant in lobby.participants
        ):
            raise HTTPException(404, "Пользователь не найден в лобби")

        await self._lobby_repository.remove_participant(lobby_id, target_id)

    async def start_game(
        self, lobby_id: str, user_id: UUID, role_set: RoleSet
    ) -> Game:
        """
        Запускает игру из лобби.

        Raises:
            HTTPException: лобби не найдено, запускает не админ или не все
                участники подключены к WebSocket
        """
        logger.debug("start_game")

        lobby = await self._lobby_repository.get_lobby_by_id(lobby_id)
        if not lobby:
            raise HTTPException(404, "Lobby not found")

        if lobby.admin.id != user_id:
            raise HTTPException(403, "Только создатель лобби может начать игру")

        for participant in lobby.participants:
            connection = await self._websocket_manager.get_room_connection(
                lobby_id, participant.id
            )
            if connection is None or connection.is_disconnected:
                raise HTTPException(409, "Не все игроки подключены")

        game = await self._game_service.create_game_from_lobby(lobby, role_set)
        await self._game_manager.start_game(game)

        return game

    def _to_response(self, lobby: Lobby) -> LobbyResponse:
        return LobbyResponse(
            status="OK",
            id=lobby.id,
            admin_id=lobby.admin.id,
            max_players=lobby.max_players,
            participants=[
                UserResponse(id=user.id, name=user.username, email=user.email)
                for user in lobby.participants
            ],
        )
