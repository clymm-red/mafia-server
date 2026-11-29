from enum import StrEnum


class Team(StrEnum):
    NONE = "None"
    # Classic mode
    CITIZEN_TEAM = "CitizenTeam"
    MAFIA_TEAM = "MafiaTeam"

    # TODO Extended mode
    NEUTRAL = "Neutral"
