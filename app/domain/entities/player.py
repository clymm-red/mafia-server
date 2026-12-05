from abc import ABC, abstractmethod
from typing import Self

from domain.enums import Role, Team, PlayerStatus
from domain.errors import (
    PlayerDisabledError,
    PlayerChosenTwiceError,
    VotedUntargetableError,
    VotedDisabledTargetError,
)
from domain.logging import get_logger
from domain.entities.user import User


logger = get_logger(__name__)


class Player:
    """
    Player is a class that contains in-game condition for a User
    """

    user: User
    role: "BaseRole"
    is_alive: bool
    votes_count: int
    status_list: list[PlayerStatus]

    def __init__(
        self,
        user: User,
        role: "BaseRole",
        status_list: list[PlayerStatus],
        is_alive: bool = True,
        votes_count: int = 0,
    ) -> None:
        self.user = user
        self.role = role
        self.status_list = status_list
        self.is_alive = is_alive
        self.votes_count = int(votes_count)

    def __getitem__(self, status: str | PlayerStatus) -> int:
        return self.status_list.count(PlayerStatus(status))

    def __iadd__(self, status: str | PlayerStatus) -> Self:
        self.status_list.append(PlayerStatus(status))
        return self

    def __str__(self) -> str:
        return (
            f"{self.user.username} ({self.role.role_name.value}) "
            f"{str(self.user.id)}\n{'=' * 80}\n\t"
            f"alive: {self.is_alive}\n\tvotes: {self.votes_count}\n\t"
            f"statuses: {', '.join(self.status_list)}"
        )

    def perform_role_action(self, target_player: Self) -> bool | None:
        logger.debug(f"{self.user.username} perform_role_action")
        actionresult = None
        if self[PlayerStatus.DISABLED]:
            logger.debug(f"{self.user.username} disabled - skip")
            self += PlayerStatus.ACTED
            raise PlayerDisabledError()

        if self.is_alive and target_player.is_alive:
            if self[PlayerStatus.ACTED]:
                actionresult = self.role.perform_action(
                    target_player, alt_mode=True
                )
            actionresult = self.role.perform_action(target_player)

        self += PlayerStatus.ACTED

        if isinstance(actionresult, bool):
            return actionresult

    def set_vote(self, target_player: Self) -> None:
        logger.debug(
            f"{self.user.username} set_vote {target_player.user.username}"
        )
        if self[PlayerStatus.DISABLED_PREV]:
            logger.debug(f"{self.user.username} cannot vote - self disabled")
            raise PlayerDisabledError()

        if (
            target_player[PlayerStatus.DISABLED_PREV]
            or not target_player.is_alive
        ):
            logger.debug(f"{self.user.username} cannot vote - target disabled")
            raise VotedDisabledTargetError()

        if target_player[PlayerStatus.UNTARGETABLE]:
            logger.debug(
                f"{self.user.username} cannot vote - target untargetable"
            )
            raise VotedUntargetableError()

        target_player.votes_count += 1

    def die(self) -> None:
        logger.debug(f"{self.user.username} died")
        self.is_alive = False


class BaseRole(ABC):
    """
    Abstract class for all roles in the game
    """

    role_name: Role
    team: Team

    @abstractmethod
    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        pass


class Citizen(BaseRole):
    """
    Inactive at night
    """

    role_name: Role = Role.CITIZEN
    team: Team = Team.CITIZEN_TEAM

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        pass


class Doctor(BaseRole):
    """
    Saves players from death
    """

    role_name: Role = Role.DOCTOR
    team: Team = Team.CITIZEN_TEAM

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        logger.debug(
            f"{self.role_name} perform_action on {target_player.user.username}"
        )
        """
        Prevent target player from dying
        """
        if target_player[PlayerStatus.HEALED_PREV]:
            raise PlayerChosenTwiceError()

        target_player += PlayerStatus.HEALED


class MafiaMember(BaseRole):
    """
    Raids players at night
    """

    role_name: Role = Role.MAFIA_MEMBER
    team: Team = Team.MAFIA_TEAM

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        """
        Kill a target player
        """
        logger.debug(
            f"{self.role_name} perform_action on {target_player.user.username}"
        )
        target_player += PlayerStatus.RAIDED


class MafiaDon(MafiaMember, BaseRole):
    """
    Looks for the Sheriff and raids with Mafia Members
    """

    role_name: Role = Role.MAFIA_DON
    team: Team = Team.MAFIA_TEAM

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        logger.debug(
            f"{self.role_name} perform_action on {target_player.user.username}"
        )

        if alt_mode:
            return target_player.role.role_name == Role.SHERIFF

        return super().perform_action(target_player)


class Sheriff(BaseRole):
    """
    Looks for the Mafia Members
    """

    role_name: Role = Role.SHERIFF
    team: Team = Team.CITIZEN_TEAM

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        """
        Get information whether target_player is from Mafia team
        """
        logger.debug(
            f"{self.role_name} perform_action on {target_player.user.username}"
        )

        return target_player.role.team == Team.MAFIA_TEAM


class Prostitute(BaseRole):
    role_name: Role = Role.PROSTITUTE
    team: Team = Team.CITIZEN_TEAM

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        """
        Prevent target player from dying
        """
        logger.debug(
            f"{self.role_name} perform_action on {target_player.user.username}"
        )

        if target_player[PlayerStatus.DISABLED_PREV]:
            raise PlayerChosenTwiceError()

        target_player += PlayerStatus.DISABLED


class Maniac(BaseRole):
    role_name: Role = Role.MANIAC
    team: Team = Team.NEUTRAL

    def perform_action(
        self, target_player: Player, alt_mode: bool = False
    ) -> bool | None:
        """
        Prevent target player from dying
        """
        logger.debug(
            f"{self.role_name} perform_action on {target_player.user.username}"
        )

        target_player += PlayerStatus.ASSAULTED
