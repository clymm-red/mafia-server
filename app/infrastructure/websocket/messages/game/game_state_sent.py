from uuid import UUID
from typing import Self
from datetime import datetime

from domain.enums import (
    Role,
    Team,
    GameStage,
    GameStatus,
)
from infrastructure.websocket.messages.game.base import GameMessage
from infrastructure.websocket.messages.base_payload import BasePayload


class GamePlayerPayload(BasePayload):
    id: UUID
    name: str
    email: str
    is_alive: bool
    is_bot: bool = False


class GameStateSentPayload(BasePayload):
    id: str
    players: list[GamePlayerPayload]
    admin: GamePlayerPayload

    start_date: datetime
    assigned_role: Role

    winner_team: Team | None
    game_status: GameStatus
    game_stage: GameStage
    finish_date: datetime | None
    round_count: int


class GameStateSentMessage(GameMessage):
    payload: GameStateSentPayload

    @classmethod
    def create(
        cls,
        id: str,
        players: list[GamePlayerPayload],
        admin: GamePlayerPayload,
        start_date: datetime,
        assigned_role: Role,
        winner_team: Team | None,
        game_status: GameStatus,
        game_stage: GameStage,
        finish_date: datetime | None,
        round_count: int,
    ) -> Self:
        return cls(
            payload=GameStateSentPayload(
                id=id,
                players=players,
                admin=admin,
                start_date=start_date,
                assigned_role=assigned_role,
                winner_team=winner_team,
                game_status=game_status,
                game_stage=game_stage,
                finish_date=finish_date,
                round_count=round_count,
            )
        )
