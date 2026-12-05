from datetime import datetime
from dataclasses import dataclass

from domain.enums import Role, Team, GameStage, GameStatus
from domain.value_objects import GamePlayerState
from domain.events.game.base import BaseGameEvent


@dataclass(frozen=True, slots=True, kw_only=True)
class GameStateSentEvent(BaseGameEvent):
    players: list[GamePlayerState]
    admin: GamePlayerState

    start_date: datetime
    assigned_role: Role

    winner_team: Team | None
    game_status: GameStatus
    game_stage: GameStage
    finish_date: datetime | None
    round_count: int
