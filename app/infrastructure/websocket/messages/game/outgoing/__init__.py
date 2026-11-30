from .game_info import GameInfo
from .game_error import GameError
from .game_event import GameEvent
from .game_state import GameState
from .game_started import GameStarted
from .game_finished import GameFinished
from .role_received import RoleReceived
from .stage_changed import StageChanged
from .game_action_request import GameActionRequest


OutgoingGameMessage = (
    GameStarted
    | GameFinished
    | GameEvent
    | GameInfo
    | GameError
    | GameActionRequest
    | StageChanged
    | RoleReceived
    | GameState
)

__all__ = [
    "GameActionRequest",
    "GameError",
    "GameEvent",
    "GameFinished",
    "GameInfo",
    "GameStarted",
    "GameState",
    "OutgoingGameMessage",
    "RoleReceived",
    "StageChanged",
]
