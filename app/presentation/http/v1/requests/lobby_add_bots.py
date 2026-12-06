from pydantic import Field

from presentation.http.base_dto import BaseDTO


class LobbyAddBots(BaseDTO):
    count: int = Field(default=1, ge=1, le=10)
