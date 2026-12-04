from enum import StrEnum


class GameEvent(StrEnum):
    """WebSocket message type"""

    ACTION_REQUEST = "ActionRequest"
    GAME_STATE = "GameState"
    EVENT = "Event"
    GAME_FINISHED = "GameFinished"
    INFO = "Info"
    STAGE_CHANGED = "StageChanged"
    ROLE_RECEIVED = "RoleReceived"
