from domain.errors.abstract import DomainError

from .lobby_full import LobbyFullError
from .lobby_not_found import LobbyNotFoundError
from .lobby_not_ready import LobbyNotReadyError
from .not_lobby_admin import NotLobbyAdminError
from .user_not_in_lobby import UserNotInLobbyError
from .user_already_in_lobby import UserAlreadyInLobbyError
from .cannot_kick_lobby_admin import CannotKickLobbyAdminError
from .action_already_performed import ActionAlreadyPerformedError
from .lobby_participant_not_found import LobbyParticipantNotFoundError


LOBBY_ERRORS: tuple[type[DomainError], ...] = (
    LobbyNotFoundError,
    LobbyFullError,
    LobbyNotReadyError,
    LobbyParticipantNotFoundError,
    NotLobbyAdminError,
    CannotKickLobbyAdminError,
    ActionAlreadyPerformedError,
    UserNotInLobbyError,
    UserAlreadyInLobbyError,
)


__all__ = [
    "LOBBY_ERRORS",
    "ActionAlreadyPerformedError",
    "CannotKickLobbyAdminError",
    "LobbyFullError",
    "LobbyNotFoundError",
    "LobbyNotReadyError",
    "LobbyParticipantNotFoundError",
    "NotLobbyAdminError",
    "UserAlreadyInLobbyError",
    "UserNotInLobbyError",
]
