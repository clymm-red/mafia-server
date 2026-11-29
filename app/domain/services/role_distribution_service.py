from random import shuffle

from domain.enums import Role, Topic
from domain.exceptions import DomainException
from domain.entities.user import User
from domain.value_objects import RoleSet
from infrastructure.logger import get_logger
from domain.entities.player import (
    Doctor,
    Player,
    Citizen,
    Sheriff,
    BaseRole,
    MafiaDon,
    Prostitute,
    MafiaMember,
)


logger = get_logger(f"{__name__}.RoleDistributionService", 30)


class RoleDistributionService:
    def __init__(self):
        pass

    async def create_players_with_roles(
        self, users: list[User], role_set: RoleSet
    ):
        """
        Получить список Player из списка User, с рапределёнными ролями
        из набора названий ролей
        """
        logger.debug(f"create_players_with_roles ({len(users)}, {role_set}")
        role_names: list[Role] = await self._get_recommended_role_names_by_list(
            len(users), role_set
        )
        logger.debug(role_names)

        roles_to_distribute: list[BaseRole] = await self._create_role_list(
            role_names
        )
        logger.debug(roles_to_distribute)
        if len(users) != len(roles_to_distribute):
            exc = DomainException(
                Topic.GAME,
                "Количество игроков не соотвествует количеству ролей - "
                f"{len(users)}",
            )
            logger.error(exc)
            raise exc

        shuffle(roles_to_distribute)
        players = [
            Player(user, role, [])
            for user, role in zip(users, roles_to_distribute)
        ]

        return players

    async def _get_recommended_role_names_by_list(
        self, player_count, role_set: RoleSet
    ) -> list[Role]:
        logger.debug("get_recommended_roles_by_list")
        players_remaining = player_count

        if player_count < 5:
            exc = DomainException(
                Topic.GAME,
                "Количество игроков не соотвествует количеству ролей - "
                f"{player_count}",
            )
            logger.error(exc)
            raise exc
        mafia_number = int(player_count // 3.1)
        logger.debug(mafia_number)
        # add mafia members
        result_role_list: list[Role] = [Role.MAFIA_MEMBER] * mafia_number
        logger.debug(result_role_list)
        players_remaining -= mafia_number
        # replace mafia member by don (if needed)
        if Role.MAFIA_DON in role_set and mafia_number > 2:
            result_role_list.remove(Role.MAFIA_MEMBER)
            result_role_list.append(Role.MAFIA_DON)
        # add sheriff (in needed)
        if Role.SHERIFF in role_set and players_remaining > 3:
            result_role_list.append(Role.SHERIFF)
            players_remaining -= 1
        if Role.DOCTOR in role_set and players_remaining > 2:
            result_role_list.append(Role.DOCTOR)
            players_remaining -= 1
        if Role.PROSTITUTE in role_set and players_remaining > 1:
            result_role_list.append(Role.PROSTITUTE)
            players_remaining -= 1

        result_role_list += [Role.CITIZEN] * players_remaining
        logger.debug(result_role_list)
        return result_role_list

    async def _create_role_list(
        self, role_name_list: list[Role]
    ) -> list[BaseRole]:
        logger.debug("_create_role_list")

        available_role_names = [
            role.__name__ for role in BaseRole.__subclasses__()
        ]
        logger.debug(available_role_names)
        if any(
            [
                role_name.value not in available_role_names
                for role_name in role_name_list
            ]
        ):
            raise DomainException(Topic.GAME, "Неизвестная роль в списке")
        roles = [
            await self._create_role_from_name(role_name)
            for role_name in role_name_list
        ]
        logger.debug(roles)
        return roles

    async def _create_role_from_name(self, role_name: str) -> BaseRole:
        logger.debug(f"_create_role_from_name ({role_name})")

        match role_name:
            case Role.CITIZEN.value:
                return Citizen()
            case Role.MAFIA_MEMBER.value:
                return MafiaMember()
            case Role.SHERIFF.value:
                return Sheriff()
            case Role.MAFIA_DON.value:
                return MafiaDon()
            case Role.PROSTITUTE.value:
                return Prostitute()
            case Role.DOCTOR.value:
                return Doctor()
            case _:
                raise DomainException(Topic.GAME, "Неизвестная роль в списке")
