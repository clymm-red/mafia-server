from domain.enums import Role
from presentation.http.base_dto import BaseDTO


class LobbyStart(BaseDTO):
    role_set: list[Role]
