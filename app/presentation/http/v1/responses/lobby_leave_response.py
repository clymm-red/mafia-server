from presentation.http.base_dto import BaseDTO


class LobbyLeaveResponse(BaseDTO):
    message: str
    lobby_id: str
