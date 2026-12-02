from enum import StrEnum


class LobbyEvent(StrEnum):
    USER_CONNECT = "UserConnect"
    USER_LEAVE = "UserLeave"
    ERROR = "Error"
    GAME_STARTED = "GameStarted"
