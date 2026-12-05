from enum import StrEnum


class GameEvent(StrEnum):
    """WebSocket message type"""

    ACTION_REQUEST = "ActionRequest"
    GAME_STATE = "GameState"
    GAME_FINISHED = "GameFinished"
    INFO = "Info"
    STAGE_CHANGED = "StageChanged"
    ROLE_RECEIVED = "RoleReceived"
    TALK_STARTED = "TalkStarted"
    TALK_ENDED = "TalkEnded"
    NIGHT_ENDED = "NightEnded"
    VOTE_STARTED = "VoteStarted"
    VOTE_CAST = "VoteCast"
    VOTE_CANDIDATES_ANNOUNCED = "VoteCandidatesAnnounced"
    LYNCH_SKIPPED = "LynchSkipped"
    PLAYER_LYNCHED = "PlayerLynched"
