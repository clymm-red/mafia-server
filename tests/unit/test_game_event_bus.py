import json
import asyncio
from uuid import UUID, uuid4
from typing import cast
from datetime import datetime
from unittest.mock import AsyncMock

from domain.enums import Role, Team, GameStage, GameStatus, EventSource
from domain.ports import RoomTokenRepository
from domain.events import (
    VoteCastEvent,
    TalkEndedEvent,
    NightEndedEvent,
    TalkStartedEvent,
    VoteStartedEvent,
    GameFinishedEvent,
    LynchSkippedEvent,
    RoleReceivedEvent,
    StageChangedEvent,
    GameStateSentEvent,
    PlayerLynchedEvent,
    RoleTurnEndedEvent,
    RoleTurnStartedEvent,
    GameActionRequestedEvent,
    RoleActionResultSentEvent,
    VoteCandidatesAnnouncedEvent,
)
from domain.value_objects import (
    Email,
    Username,
    PlayerRef,
    GamePlayerState,
)
from infrastructure.websocket.messages import (
    VoteCastMessage,
    TalkEndedMessage,
    NightEndedMessage,
    TalkStartedMessage,
    VoteStartedMessage,
    GameFinishedMessage,
    LynchSkippedMessage,
    RoleReceivedMessage,
    StageChangedMessage,
    GameStateSentMessage,
    PlayerLynchedMessage,
    RoleTurnEndedMessage,
    RoleTurnStartedMessage,
    GameActionRequestedMessage,
    RoleActionResultSentMessage,
    VoteCandidatesAnnouncedMessage,
)
from infrastructure.websocket.event_bus import WebSocketEventBus
from infrastructure.websocket.websocket_manager import WebSocketManager
from infrastructure.websocket.game_event_handler import (
    GameWebSocketEventHandler,
)
from infrastructure.websocket.lobby_event_handler import (
    LobbyWebSocketEventHandler,
)


def _make_event_bus() -> tuple[WebSocketEventBus, AsyncMock]:
    manager = AsyncMock(spec=WebSocketManager)
    room_tokens = AsyncMock(spec=RoomTokenRepository)
    lobby_handler = LobbyWebSocketEventHandler(
        cast(WebSocketManager, manager), room_tokens
    )
    game_handler = GameWebSocketEventHandler(cast(WebSocketManager, manager))
    return WebSocketEventBus(lobby_handler, game_handler), manager


def _player_ref(name: str = "Alice") -> PlayerRef:
    return PlayerRef(id=uuid4(), username=Username(name))


def _player_state(
    name: str = "Alice", is_alive: bool = True
) -> GamePlayerState:
    return GamePlayerState(
        id=uuid4(),
        username=Username(name),
        email=Email(f"{name.lower()}@example.com"),
        is_alive=is_alive,
    )


def test_talk_started_broadcasts_with_player() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player = _player_ref("Alice")

        await event_bus.publish(
            TalkStartedEvent(
                game_id="game-1", text="Говорит игрок Alice", player=player
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, TalkStartedMessage)
        assert room_id == "game-1"
        assert message.payload.player.id == player.id
        assert message.payload.player.name == "Alice"

    asyncio.run(scenario())


def test_game_event_source_is_propagated_to_message() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player = _player_ref("Alice")

        await event_bus.publish(
            TalkStartedEvent(
                game_id="game-1",
                text="Говорит игрок Alice",
                player=player,
                source=EventSource.COMMENTATOR,
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, _ = manager.send_broadcast.await_args.args
        assert isinstance(message, TalkStartedMessage)
        assert message.source == EventSource.COMMENTATOR
        assert json.loads(message.to_json())["source"] == "Commentator"

    asyncio.run(scenario())


def test_game_action_requested_sends_to_recipients() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        first_id, second_id = uuid4(), uuid4()

        await event_bus.publish(
            GameActionRequestedEvent(
                game_id="game-1",
                text="Выберите цель",
                timeout=30,
                recipients=[first_id, second_id],
            )
        )

        manager.send_broadcast.assert_not_awaited()
        manager.send_to_many.assert_awaited_once()
        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, GameActionRequestedMessage)
        assert room_id == "game-1"
        assert recipients == [first_id, second_id]
        assert message.payload.timeout == 30

    asyncio.run(scenario())


def test_role_action_result_sent_targets_actors() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        actor_id = uuid4()

        await event_bus.publish(
            RoleActionResultSentEvent(
                game_id="game-1",
                text="Результат проверки: True",
                recipients=[actor_id],
            )
        )

        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, RoleActionResultSentMessage)
        assert room_id == "game-1"
        assert recipients == [actor_id]

    asyncio.run(scenario())


def test_night_ended_broadcast_and_personal() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        dead_player = _player_ref("Alice")

        await event_bus.publish(
            NightEndedEvent(
                game_id="game-1",
                text="Ночью выбыли: Alice",
                dead_players=[dead_player],
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, _ = manager.send_broadcast.await_args.args
        assert isinstance(message, NightEndedMessage)
        assert message.payload.dead_players[0].id == dead_player.id

        manager.reset_mock()

        await event_bus.publish(
            NightEndedEvent(
                game_id="game-1",
                text="Вы выбыли этой ночью",
                dead_players=[dead_player],
                recipients=[dead_player.id],
            )
        )

        manager.send_broadcast.assert_not_awaited()
        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, NightEndedMessage)
        assert room_id == "game-1"
        assert recipients == [dead_player.id]

    asyncio.run(scenario())


def test_empty_recipients_sends_to_nobody() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            NightEndedEvent(
                game_id="game-1",
                text="Ночью никто не выбыл",
                dead_players=[],
                recipients=[],
            )
        )

        manager.send_broadcast.assert_not_awaited()
        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, NightEndedMessage)
        assert room_id == "game-1"
        assert recipients == []

    asyncio.run(scenario())


def test_player_lynched_is_sent_to_victim() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player = _player_ref("Alice")

        await event_bus.publish(
            PlayerLynchedEvent(
                game_id="game-1",
                text="Вы выбыли из игры",
                player=player,
                recipients=[player.id],
            )
        )

        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, PlayerLynchedMessage)
        assert room_id == "game-1"
        assert recipients == [player.id]
        assert message.payload.player.name == "Alice"

    asyncio.run(scenario())


def test_role_received_is_sent_to_player() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player_id = uuid4()

        await event_bus.publish(
            RoleReceivedEvent(
                game_id="game-1",
                text="Вам досталась роль Sheriff",
                role=Role.SHERIFF,
                recipients=[player_id],
            )
        )

        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, RoleReceivedMessage)
        assert room_id == "game-1"
        assert recipients == [player_id]
        assert message.payload.role == Role.SHERIFF

    asyncio.run(scenario())


def test_stage_changed_broadcasts() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            StageChangedEvent(
                game_id="game-1",
                new_stage=GameStage.NIGHT,
                text="Город засыпает",
            )
        )

        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, StageChangedMessage)
        assert room_id == "game-1"
        assert message.source == EventSource.SYSTEM
        assert message.payload.new_stage == GameStage.NIGHT

    asyncio.run(scenario())


def test_game_finished_broadcasts() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            GameFinishedEvent(
                game_id="game-1", text="Игра окончилась победой MafiaTeam"
            )
        )

        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, GameFinishedMessage)
        assert room_id == "game-1"
        assert message.payload.text == "Игра окончилась победой MafiaTeam"

    asyncio.run(scenario())


def test_vote_cast_maps_player_and_target() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player = _player_ref("Alice")
        target = _player_ref("Bob")

        await event_bus.publish(
            VoteCastEvent(
                game_id="game-1",
                text="Alice проголосовал за Bob",
                player=player,
                target=target,
            )
        )

        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, VoteCastMessage)
        assert room_id == "game-1"
        assert message.payload.player.id == player.id
        assert message.payload.target.id == target.id

    asyncio.run(scenario())


def test_vote_candidates_announced_maps_candidates() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        candidates = [_player_ref("Alice"), _player_ref("Bob")]

        await event_bus.publish(
            VoteCandidatesAnnouncedEvent(
                game_id="game-1",
                text="Кандидаты на выбытие: Alice, Bob",
                candidates=candidates,
            )
        )

        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, VoteCandidatesAnnouncedMessage)
        assert room_id == "game-1"
        assert [item.id for item in message.payload.candidates] == [
            player.id for player in candidates
        ]

    asyncio.run(scenario())


def test_game_state_sent_targets_user() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        user_id: UUID = uuid4()
        admin = _player_state("Alice")
        players = [admin, _player_state("Bob", is_alive=False)]

        await event_bus.publish(
            GameStateSentEvent(
                game_id="game-1",
                recipients=[user_id],
                players=players,
                admin=admin,
                start_date=datetime.now(),
                assigned_role=Role.SHERIFF,
                winner_team=Team.NONE,
                game_status=GameStatus.IN_PROGRESS,
                game_stage=GameStage.NIGHT,
                finish_date=None,
                round_count=2,
            )
        )

        message, room_id, recipients = manager.send_to_many.await_args.args
        assert isinstance(message, GameStateSentMessage)
        assert room_id == "game-1"
        assert recipients == [user_id]
        assert message.payload.id == "game-1"
        assert message.payload.admin.name == "Alice"
        assert message.payload.assigned_role == Role.SHERIFF
        assert [item.is_alive for item in message.payload.players] == [
            True,
            False,
        ]

    asyncio.run(scenario())


def test_talk_ended_broadcasts_with_player() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player = _player_ref("Alice")

        await event_bus.publish(
            TalkEndedEvent(
                game_id="game-1",
                text="Игрок Alice закончил говорить",
                player=player,
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, TalkEndedMessage)
        assert room_id == "game-1"
        assert message.payload.player.id == player.id
        assert message.payload.player.name == "Alice"

    asyncio.run(scenario())


def test_vote_started_broadcasts_with_player() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()
        player = _player_ref("Alice")

        await event_bus.publish(
            VoteStartedEvent(
                game_id="game-1",
                text="Голосует игрок Alice",
                player=player,
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, VoteStartedMessage)
        assert room_id == "game-1"
        assert message.payload.player.id == player.id
        assert message.payload.player.name == "Alice"

    asyncio.run(scenario())


def test_role_turn_started_broadcasts() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            RoleTurnStartedEvent(
                game_id="game-1",
                text="Sheriff начинает свой ход",
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, RoleTurnStartedMessage)
        assert room_id == "game-1"
        assert message.payload.text == "Sheriff начинает свой ход"

    asyncio.run(scenario())


def test_role_turn_ended_broadcasts() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            RoleTurnEndedEvent(
                game_id="game-1",
                text="Sheriff завершил свой ход и засыпает",
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, RoleTurnEndedMessage)
        assert room_id == "game-1"
        assert message.payload.text == ("Sheriff завершил свой ход и засыпает")

    asyncio.run(scenario())


def test_lynch_skipped_broadcasts() -> None:
    async def scenario() -> None:
        event_bus, manager = _make_event_bus()

        await event_bus.publish(
            LynchSkippedEvent(
                game_id="game-1",
                text="Город не определился с кандидатом на выбытие",
            )
        )

        manager.send_broadcast.assert_awaited_once()
        message, room_id = manager.send_broadcast.await_args.args
        assert isinstance(message, LynchSkippedMessage)
        assert room_id == "game-1"
        assert message.payload.text == (
            "Город не определился с кандидатом на выбытие"
        )

    asyncio.run(scenario())
