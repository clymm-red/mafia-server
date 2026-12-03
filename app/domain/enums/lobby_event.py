from enum import StrEnum


class LobbyEvent(StrEnum):
    USER_JOINED = "UserJoined"
    USER_LEFT = "UserLeft"
    USER_CONNECTED = "UserConnected"
    USER_DISCONNECTED = "UserDisconnected"
    USER_KICKED = "UserKicked"
    LOBBY_DELETED = "LobbyDeleted"
    ERROR = "Error"
    GAME_STARTED = "GameStarted"
