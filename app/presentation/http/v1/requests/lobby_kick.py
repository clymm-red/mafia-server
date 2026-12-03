from uuid import UUID

from presentation.http.base_dto import BaseDTO


class LobbyKick(BaseDTO):
    target_id: UUID
