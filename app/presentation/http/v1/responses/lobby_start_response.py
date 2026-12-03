from presentation.http.base_dto import BaseDTO


class LobbyStartResponse(BaseDTO):
    status: str
    game_id: str
