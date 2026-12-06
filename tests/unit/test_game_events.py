"""Тесты игровых WebSocket-событий: имена и camelCase payload'ов."""

import json
from uuid import uuid4
from collections.abc import Callable

from infrastructure.websocket.messages import (
    VoteCastMessage,
    TalkEndedMessage,
    NightEndedMessage,
    TalkStartedMessage,
    VoteStartedMessage,
    GameFinishedMessage,
    LynchSkippedMessage,
    PlayerLynchedMessage,
    RoleTurnEndedMessage,
    RoleTurnStartedMessage,
    GameActionRequestedMessage,
    RoleActionResultSentMessage,
    VoteCandidatesAnnouncedMessage,
)
from infrastructure.websocket.messages.game.vote_cast import (
    VoteCastPlayerPayload,
)
from infrastructure.websocket.messages.game.talk_ended import (
    TalkEndedPlayerPayload,
)
from infrastructure.websocket.messages.game.night_ended import (
    NightEndedPlayerPayload,
)
from infrastructure.websocket.messages.game.talk_started import (
    TalkStartedPlayerPayload,
)
from infrastructure.websocket.messages.game.vote_started import (
    VoteStartedPlayerPayload,
)
from infrastructure.websocket.messages.game.player_lynched import (
    PlayerLynchedPlayerPayload,
)
from infrastructure.websocket.messages.game.vote_candidates_announced import (
    VoteCandidatesAnnouncedPlayerPayload,
)


def _player[T](name: str, payload_type: Callable[..., T]) -> T:
    return payload_type(id=uuid4(), name=name)


def test_talk_started_has_player() -> None:
    player = _player("Alice", TalkStartedPlayerPayload)
    event = TalkStartedMessage.create(text="Говорит игрок Alice", player=player)

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "TalkStarted"
    assert dumped["payload"]["player"] == {
        "id": str(player.id),
        "name": "Alice",
    }


def test_talk_ended_has_player() -> None:
    player = _player("Alice", TalkEndedPlayerPayload)
    event = TalkEndedMessage.create(
        text="Alice закончил говорить", player=player
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "TalkEnded"
    assert dumped["payload"]["player"]["name"] == "Alice"


def test_night_ended_has_dead_players() -> None:
    dead_players = [
        _player("Alice", NightEndedPlayerPayload),
        _player("Bob", NightEndedPlayerPayload),
    ]
    event = NightEndedMessage.create(
        text="Ночью выбыли: Alice, Bob", dead_players=dead_players
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "NightEnded"
    assert [item["name"] for item in dumped["payload"]["deadPlayers"]] == [
        "Alice",
        "Bob",
    ]


def test_vote_started_has_player() -> None:
    player = _player("Alice", VoteStartedPlayerPayload)
    event = VoteStartedMessage.create(
        text="Голосует игрок Alice", player=player
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "VoteStarted"
    assert dumped["payload"]["player"]["name"] == "Alice"


def test_vote_cast_has_player_and_target() -> None:
    player = _player("Alice", VoteCastPlayerPayload)
    target = _player("Bob", VoteCastPlayerPayload)
    event = VoteCastMessage.create(
        text="Alice проголосовал за Bob",
        player=player,
        target=target,
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "VoteCast"
    assert dumped["payload"]["player"]["name"] == "Alice"
    assert dumped["payload"]["target"]["name"] == "Bob"


def test_vote_candidates_announced_has_candidates() -> None:
    candidates = [
        _player("Alice", VoteCandidatesAnnouncedPlayerPayload),
        _player("Bob", VoteCandidatesAnnouncedPlayerPayload),
    ]
    event = VoteCandidatesAnnouncedMessage.create(
        text="Кандидаты на выбытие: Alice, Bob",
        candidates=candidates,
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "VoteCandidatesAnnounced"
    assert [item["name"] for item in dumped["payload"]["candidates"]] == [
        "Alice",
        "Bob",
    ]


def test_lynch_skipped_has_only_text() -> None:
    event = LynchSkippedMessage.create(
        text="Город не определился с кандидатом на выбытие"
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "LynchSkipped"
    assert dumped["payload"] == {
        "text": "Город не определился с кандидатом на выбытие"
    }


def test_player_lynched_has_player() -> None:
    player = _player("Alice", PlayerLynchedPlayerPayload)
    event = PlayerLynchedMessage.create(
        text="Игрок Alice выбыл из игры", player=player
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "PlayerLynched"
    assert dumped["payload"]["player"]["name"] == "Alice"


def test_game_finished_still_works() -> None:
    event = GameFinishedMessage.create(text="Игра окончилась")

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "GameFinished"


def test_role_turn_started_uses_class_name() -> None:
    event = RoleTurnStartedMessage.create(text="Начинает свой ход")

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "RoleTurnStarted"
    assert dumped["topic"] == "Game"
    assert dumped["payload"] == {"text": "Начинает свой ход"}


def test_role_turn_ended_uses_class_name() -> None:
    event = RoleTurnEndedMessage.create(text="Завершил свой ход и засыпает")

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "RoleTurnEnded"
    assert dumped["topic"] == "Game"
    assert dumped["payload"] == {"text": "Завершил свой ход и засыпает"}


def test_role_action_result_sent_uses_class_name() -> None:
    event = RoleActionResultSentMessage.create(text="Результат проверки: True")

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "RoleActionResultSent"
    assert dumped["topic"] == "Game"
    assert dumped["payload"] == {"text": "Результат проверки: True"}


def test_game_action_requested_uses_past_tense_name() -> None:
    event = GameActionRequestedMessage.create(
        text="Выберите игрока", timeout=30
    )

    dumped = json.loads(event.to_json())
    assert dumped["event"] == "GameActionRequested"
    assert dumped["topic"] == "Game"


def test_game_event_envelope_shape() -> None:
    event = RoleTurnStartedMessage.create(text="Информация")

    dumped = json.loads(event.to_json())

    assert set(dumped) == {
        "topic",
        "event",
        "timestamp",
        "source",
        "payload",
    }
    assert dumped["source"] == "System"
