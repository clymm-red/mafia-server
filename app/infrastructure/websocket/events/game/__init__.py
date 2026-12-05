from .game_info import GameInfo
from .vote_cast import VoteCast
from .game_state import GameState
from .talk_ended import TalkEnded
from .night_ended import NightEnded
from .talk_started import TalkStarted
from .vote_started import VoteStarted
from .game_finished import GameFinished
from .lynch_skipped import LynchSkipped
from .role_received import RoleReceived
from .stage_changed import StageChanged
from .player_lynched import PlayerLynched
from .game_action_request import GameActionRequest
from .vote_candidates_announced import VoteCandidatesAnnounced


GameEvent = (
    GameFinished
    | GameInfo
    | GameActionRequest
    | StageChanged
    | RoleReceived
    | GameState
    | TalkStarted
    | TalkEnded
    | NightEnded
    | VoteStarted
    | VoteCast
    | VoteCandidatesAnnounced
    | LynchSkipped
    | PlayerLynched
)

__all__ = [
    "GameActionRequest",
    "GameEvent",
    "GameFinished",
    "GameInfo",
    "GameState",
    "LynchSkipped",
    "NightEnded",
    "PlayerLynched",
    "RoleReceived",
    "StageChanged",
    "TalkEnded",
    "TalkStarted",
    "VoteCandidatesAnnounced",
    "VoteCast",
    "VoteStarted",
]
