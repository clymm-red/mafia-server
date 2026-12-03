from uuid import UUID

from presentation.http.base_dto import BaseDTO


class LobbyKickResponse(BaseDTO):
    user_id: UUID
