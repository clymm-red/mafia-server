from application.dto import UserRoomDTO
from presentation.http.v1.responses import RoomResponse


def to_room_response(room: UserRoomDTO) -> RoomResponse:
    return RoomResponse(room_id=room.room_id, is_lobby=room.is_lobby)
