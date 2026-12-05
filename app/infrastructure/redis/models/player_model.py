from typing import Any, Self

from domain.enums import Role


class PlayerModel:
    user_id: str
    is_alive: int
    votes_count: int
    role_name: Role
    status_list: str

    def __init__(
        self,
        user_id: str,
        is_alive: int,
        votes_count: int,
        role_name: Role,
        status_list: str,
    ) -> None:
        self.user_id = user_id
        self.is_alive = is_alive
        self.votes_count = int(votes_count)
        self.role_name = role_name
        self.status_list = status_list

    def to_dict(self) -> dict[Any, Any]:
        return {
            "user_id": self.user_id,
            "is_alive": self.is_alive,
            "votes_count": self.votes_count,
            "role_name": self.role_name,
            "status_list": self.status_list,
        }

    @classmethod
    def from_redis_data(cls, data: dict[str, Any]) -> Self:
        return cls(
            user_id=data["user_id"],
            is_alive=data["is_alive"],
            votes_count=data["votes_count"],
            role_name=Role(data["role_name"]),
            status_list=data["status_list"],
        )
