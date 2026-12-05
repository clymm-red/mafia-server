from domain.errors.abstract import DomainError

from .invalid_email import InvalidEmailError
from .invalid_token import InvalidTokenError
from .missing_token import MissingTokenError
from .invalid_avatar import InvalidAvatarError
from .user_not_found import UserNotFoundError
from .avatar_not_found import AvatarNotFoundError
from .invalid_username import InvalidUsernameError
from .room_access_denied import RoomAccessDeniedError
from .invalid_credentials import InvalidCredentialsError
from .user_already_exists import UserAlreadyExistsError
from .avatar_file_required import AvatarFileRequiredError
from .room_session_invalid import RoomSessionInvalidError
from .room_session_replaced import RoomSessionReplacedError


OTHER_ERRORS: tuple[type[DomainError], ...] = (
    UserNotFoundError,
    UserAlreadyExistsError,
    InvalidCredentialsError,
    InvalidTokenError,
    MissingTokenError,
    InvalidUsernameError,
    InvalidEmailError,
    AvatarNotFoundError,
    AvatarFileRequiredError,
    InvalidAvatarError,
    RoomAccessDeniedError,
    RoomSessionInvalidError,
    RoomSessionReplacedError,
)


__all__ = [
    "OTHER_ERRORS",
    "AvatarFileRequiredError",
    "AvatarNotFoundError",
    "InvalidAvatarError",
    "InvalidCredentialsError",
    "InvalidEmailError",
    "InvalidTokenError",
    "InvalidUsernameError",
    "MissingTokenError",
    "RoomAccessDeniedError",
    "RoomSessionInvalidError",
    "RoomSessionReplacedError",
    "UserAlreadyExistsError",
    "UserNotFoundError",
]
