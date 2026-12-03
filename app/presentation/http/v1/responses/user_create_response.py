from presentation.http.base_dto import BaseDTO


class UserCreateResponse(BaseDTO):
    message: str
    access_token: str
    refresh_token: str
