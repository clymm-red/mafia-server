from datetime import datetime

from presentation.http.base_dto import BaseDTO


class RoomTokenResponse(BaseDTO):
    token: str
    expires_at: datetime
