from typing import get_args

from .base import BaseGameEvent
from .vote_cast import VoteCastEvent
from .talk_ended import TalkEndedEvent
from .night_ended import NightEndedEvent
from .talk_started import TalkStartedEvent
from .vote_started import VoteStartedEvent
from .game_finished import GameFinishedEvent
from .lynch_skipped import LynchSkippedEvent
from .role_received import RoleReceivedEvent
from .stage_changed import StageChangedEvent
from .player_lynched import PlayerLynchedEvent
from .game_state_sent import GameStateSentEvent
from .role_turn_ended import RoleTurnEndedEvent
from .role_turn_started import RoleTurnStartedEvent
from .game_action_requested import GameActionRequestedEvent
from .role_action_result_sent import RoleActionResultSentEvent
from .vote_candidates_announced import VoteCandidatesAnnouncedEvent


GameDomainEvent = (
    GameFinishedEvent
    | TalkStartedEvent
    | TalkEndedEvent
    | GameActionRequestedEvent
    | RoleTurnStartedEvent
    | RoleTurnEndedEvent
    | RoleActionResultSentEvent
    | NightEndedEvent
    | VoteStartedEvent
    | VoteCastEvent
    | VoteCandidatesAnnouncedEvent
    | LynchSkippedEvent
    | PlayerLynchedEvent
    | RoleReceivedEvent
    | StageChangedEvent
    | GameStateSentEvent
)

GAME_EVENT_TYPES: tuple[type, ...] = get_args(GameDomainEvent)

__all__ = [
    "BaseGameEvent",
    "GAME_EVENT_TYPES",
    "GameActionRequestedEvent",
    "GameDomainEvent",
    "GameFinishedEvent",
    "GameStateSentEvent",
    "LynchSkippedEvent",
    "NightEndedEvent",
    "PlayerLynchedEvent",
    "RoleActionResultSentEvent",
    "RoleReceivedEvent",
    "RoleTurnEndedEvent",
    "RoleTurnStartedEvent",
    "StageChangedEvent",
    "TalkEndedEvent",
    "TalkStartedEvent",
    "VoteCandidatesAnnouncedEvent",
    "VoteCastEvent",
    "VoteStartedEvent",
]
