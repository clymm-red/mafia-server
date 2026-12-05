from .base import DomainError
from .conflict import ConflictError
from .not_found import ModelNotFoundError
from .already_exists import ModelAlreadyExistsError
from .authentication import AuthenticationError
from .invalid_action import InvalidActionError
from .input_validation import InputValidationError
from .permission_denied import PermissionDeniedError


ABSTRACT_ERRORS: tuple[type[DomainError], ...] = (
    ModelNotFoundError,
    ModelAlreadyExistsError,
    AuthenticationError,
    PermissionDeniedError,
    InputValidationError,
    ConflictError,
    InvalidActionError,
)


__all__ = [
    "ABSTRACT_ERRORS",
    "AuthenticationError",
    "ConflictError",
    "DomainError",
    "InputValidationError",
    "InvalidActionError",
    "ModelAlreadyExistsError",
    "ModelNotFoundError",
    "PermissionDeniedError",
]
