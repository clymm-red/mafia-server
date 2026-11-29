from enum import StrEnum


class GameAction(StrEnum):
    VOTE = "Vote"
    ROLE_ACTION = "RoleAction"
    END_TALK = "EndTalk"
    LEAVE = "Leave"
