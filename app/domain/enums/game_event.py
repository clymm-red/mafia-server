from enum import StrEnum


class GameEvent(StrEnum):
    """WebSocket message type"""

    ACTION_REQUEST = "ActionRequest"
    GAME_DATA = "GameData"
    ERROR = "Error"
    EVENT = "Event"
    GAME_FINISH = "GameFinish"
    INFO = "Info"
    NEW_STAGE = "NewStage"
    ROLE = "Role"
    GAME_START = "GameStart"
