from enum import StrEnum


class GameEvent(StrEnum):
    """WebSocket message type"""

    ACTION_REQUEST = "ActionRequest"
    GAME_STATE = "GameState"
    ERROR = "Error"
    EVENT = "Event"
    GAME_FINISHED = "GameFinished"
    INFO = "Info"
    STAGE_CHANGED = "StageChanged"
    ROLE_RECEIVED = "RoleReceived"
    GAME_STARTED = "GameStarted"
