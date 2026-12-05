from domain.errors.abstract import DomainError

from .game_setup import GameSetupError
from .game_not_found import GameNotFoundError
from .player_disabled import PlayerDisabledError
from .invalid_role_set import InvalidRoleSetError
from .voted_untargetable import VotedUntargetableError
from .player_chosen_twice import PlayerChosenTwiceError
from .game_already_started import GameAlreadyStartedError
from .game_target_required import GameTargetRequiredError
from .unexpected_game_stage import UnexpectedGameStageError
from .voted_disabled_target import VotedDisabledTargetError
from .unexpected_game_action import UnexpectedGameActionError
from .game_participant_not_found import GameParticipantNotFoundError


GAME_ERRORS: tuple[type[DomainError], ...] = (
    GameNotFoundError,
    GameParticipantNotFoundError,
    GameAlreadyStartedError,
    GameSetupError,
    GameTargetRequiredError,
    UnexpectedGameActionError,
    UnexpectedGameStageError,
    PlayerDisabledError,
    PlayerChosenTwiceError,
    VotedDisabledTargetError,
    VotedUntargetableError,
    InvalidRoleSetError,
)


__all__ = [
    "GAME_ERRORS",
    "GameAlreadyStartedError",
    "GameNotFoundError",
    "GameParticipantNotFoundError",
    "GameSetupError",
    "GameTargetRequiredError",
    "InvalidRoleSetError",
    "PlayerChosenTwiceError",
    "PlayerDisabledError",
    "UnexpectedGameActionError",
    "UnexpectedGameStageError",
    "VotedDisabledTargetError",
    "VotedUntargetableError",
]
