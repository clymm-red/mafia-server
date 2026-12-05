from application.dto import AuthenticatedUserDTO
from domain.entities.user import User


def to_authenticated_user_dto(user: User) -> AuthenticatedUserDTO:
    return AuthenticatedUserDTO(
        id=user.id,
        username=str(user.username),
        email=str(user.email),
    )
