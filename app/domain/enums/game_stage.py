from enum import StrEnum


class GameStage(StrEnum):
    DAY_INTRO = "DayIntro"
    DAY_TALK = "DayTalk"
    DAY_VOTE = "DayVote"
    NIGHT = "Night"
