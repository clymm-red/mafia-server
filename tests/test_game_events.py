"""Тесты игровых WebSocket-событий: имена и camelCase payload'ов."""

import json
from uuid import uuid4

from domain.enums import GameEvent
from infrastructure.websocket.events import (
    VoteCast,
    TalkEnded,
    NightEnded,
    TalkStarted,
    VoteStarted,
    GameFinished,
    LynchSkipped,
    PlayerLynched,
    VoteCandidatesAnnounced,
)
from infrastructure.websocket.events.game.payloads import (
    GamePlayerRefPayload,
)


def _player(name: str) -> GamePlayerRefPayload:
    return GamePlayerRefPayload(id=uuid4(), name=name)


def test_talk_started_has_player() -> None:
    player = _player("Alice")
    event = TalkStarted.create(text="Говорит игрок Alice", player=player)

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.TALK_STARTED
    assert dumped["payload"]["player"] == {
        "id": str(player.id),
        "name": "Alice",
    }


def test_talk_ended_has_player() -> None:
    player = _player("Alice")
    event = TalkEnded.create(text="Alice закончил говорить", player=player)

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.TALK_ENDED
    assert dumped["payload"]["player"]["name"] == "Alice"


def test_night_ended_has_dead_players() -> None:
    dead_players = [_player("Alice"), _player("Bob")]
    event = NightEnded.create(
        text="Ночью выбыли: Alice, Bob", dead_players=dead_players
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.NIGHT_ENDED
    assert [item["name"] for item in dumped["payload"]["deadPlayers"]] == [
        "Alice",
        "Bob",
    ]


def test_vote_started_has_player() -> None:
    player = _player("Alice")
    event = VoteStarted.create(text="Голосует игрок Alice", player=player)

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.VOTE_STARTED
    assert dumped["payload"]["player"]["name"] == "Alice"


def test_vote_cast_has_player_and_target() -> None:
    player = _player("Alice")
    target = _player("Bob")
    event = VoteCast.create(
        text="Alice проголосовал за Bob",
        player=player,
        target=target,
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.VOTE_CAST
    assert dumped["payload"]["player"]["name"] == "Alice"
    assert dumped["payload"]["target"]["name"] == "Bob"


def test_vote_candidates_announced_has_candidates() -> None:
    candidates = [_player("Alice"), _player("Bob")]
    event = VoteCandidatesAnnounced.create(
        text="Кандидаты на выбытие: Alice, Bob",
        candidates=candidates,
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.VOTE_CANDIDATES_ANNOUNCED
    assert [item["name"] for item in dumped["payload"]["candidates"]] == [
        "Alice",
        "Bob",
    ]


def test_lynch_skipped_has_only_text() -> None:
    event = LynchSkipped.create(
        text="Город не определился с кандидатом на выбытие"
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.LYNCH_SKIPPED
    assert dumped["payload"] == {
        "text": "Город не определился с кандидатом на выбытие"
    }


def test_player_lynched_has_player() -> None:
    player = _player("Alice")
    event = PlayerLynched.create(
        text="Игрок Alice выбыл из игры", player=player
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.PLAYER_LYNCHED
    assert dumped["payload"]["player"]["name"] == "Alice"


def test_game_finished_still_works() -> None:
    event = GameFinished.create(text="Игра окончилась")

    dumped = json.loads(event.to_json())
    assert dumped["event"] == GameEvent.GAME_FINISHED
