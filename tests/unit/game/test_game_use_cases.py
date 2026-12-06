import asyncio
from uuid import UUID, uuid4
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from domain.enums import GameStage, GameAction
from domain.ports import WebSocketNotifier
from domain.errors import (
    PlayerDisabledError,
    PlayerChosenTwiceError,
    UnexpectedGameStageError,
    GameParticipantNotFoundError,
)
from domain.exceptions import DomainException
from application.services import GameService, GameManagerService
from application.use_cases.game import (
    VoteUseCase,
    EndTalkUseCase,
    LeaveGameUseCase,
    RoleActionUseCase,
)


def _player(user_id: UUID) -> SimpleNamespace:
    return SimpleNamespace(user=SimpleNamespace(id=user_id))


def _game(
    stage: GameStage, player_ids: tuple[UUID, ...] = ()
) -> SimpleNamespace:
    return SimpleNamespace(
        game_stage=stage,
        players=[_player(user_id) for user_id in player_ids],
    )


def _game_manager() -> AsyncMock:
    return AsyncMock(spec=GameManagerService)


def test_role_action_sets_event_with_result() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.NIGHT, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_service.process_role_action.return_value = True
        game_manager = _game_manager()
        use_case = RoleActionUseCase(game_service, game_manager)

        await use_case.execute("game-1", actor_id, target_id)

        game_service.process_role_action.assert_awaited_once_with(
            actor_id, "game-1", target_id
        )
        game_manager.set_event.assert_awaited_once_with(
            "game-1", f"{GameAction.ROLE_ACTION}|True|{target_id}"
        )

    asyncio.run(scenario())


def test_role_action_consumes_turn_on_wrong_stage() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.DAY_TALK, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        use_case = RoleActionUseCase(game_service, game_manager)

        with pytest.raises(UnexpectedGameStageError):
            await use_case.execute("game-1", actor_id, target_id)

        game_service.process_role_action.assert_not_awaited()
        game_manager.set_event.assert_awaited_once_with(
            "game-1", f"{GameAction.ROLE_ACTION}|"
        )

    asyncio.run(scenario())


def test_role_action_consumes_turn_on_domain_error() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.NIGHT, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_service.process_role_action.side_effect = PlayerChosenTwiceError()
        game_manager = _game_manager()
        use_case = RoleActionUseCase(game_service, game_manager)

        with pytest.raises(PlayerChosenTwiceError):
            await use_case.execute("game-1", actor_id, target_id)

        game_manager.set_event.assert_awaited_once_with(
            "game-1", f"{GameAction.ROLE_ACTION}|"
        )

    asyncio.run(scenario())


def test_vote_sets_event_with_target() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.DAY_VOTE, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        use_case = VoteUseCase(game_service, game_manager)

        await use_case.execute("game-1", actor_id, target_id)

        game_manager.set_event.assert_awaited_once_with(
            "game-1", f"{GameAction.VOTE}|{target_id}"
        )

    asyncio.run(scenario())


def test_vote_consumes_turn_when_player_disabled() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.DAY_VOTE, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_service.process_vote.side_effect = PlayerDisabledError()
        game_manager = _game_manager()
        use_case = VoteUseCase(game_service, game_manager)

        with pytest.raises(PlayerDisabledError):
            await use_case.execute("game-1", actor_id, target_id)

        game_manager.set_event.assert_awaited_once_with(
            "game-1", f"{GameAction.VOTE}|"
        )

    asyncio.run(scenario())


def test_vote_does_not_consume_turn_on_other_error() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.DAY_VOTE, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_service.process_vote.side_effect = DomainException("boom")
        game_manager = _game_manager()
        use_case = VoteUseCase(game_service, game_manager)

        with pytest.raises(DomainException):
            await use_case.execute("game-1", actor_id, target_id)

        game_manager.set_event.assert_not_awaited()

    asyncio.run(scenario())


def test_vote_rejects_wrong_stage() -> None:
    async def scenario() -> None:
        actor_id, target_id = uuid4(), uuid4()
        game = _game(GameStage.NIGHT, (actor_id, target_id))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        use_case = VoteUseCase(game_service, game_manager)

        with pytest.raises(UnexpectedGameStageError):
            await use_case.execute("game-1", actor_id, target_id)

        game_service.process_vote.assert_not_awaited()
        game_manager.set_event.assert_not_awaited()

    asyncio.run(scenario())


def test_end_talk_sets_event() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        game = _game(GameStage.DAY_TALK, (user_id,))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        use_case = EndTalkUseCase(game_service, game_manager)

        await use_case.execute("game-1", user_id)

        game_manager.set_event.assert_awaited_once_with(
            "game-1", GameAction.END_TALK
        )

    asyncio.run(scenario())


def test_end_talk_rejects_wrong_stage() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        game = _game(GameStage.NIGHT, (user_id,))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        use_case = EndTalkUseCase(game_service, game_manager)

        with pytest.raises(UnexpectedGameStageError):
            await use_case.execute("game-1", user_id)

        game_manager.set_event.assert_not_awaited()

    asyncio.run(scenario())


def test_end_talk_rejects_non_participant() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        game = _game(GameStage.DAY_TALK, (uuid4(),))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        use_case = EndTalkUseCase(game_service, game_manager)

        with pytest.raises(GameParticipantNotFoundError):
            await use_case.execute("game-1", user_id)

        game_manager.set_event.assert_not_awaited()

    asyncio.run(scenario())


def test_leave_sets_event_and_disconnects() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        game = _game(GameStage.DAY_TALK, (user_id,))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        websocket_manager = AsyncMock(spec=WebSocketNotifier)
        use_case = LeaveGameUseCase(
            game_service, game_manager, websocket_manager
        )

        await use_case.execute("game-1", user_id)

        game_manager.set_event.assert_awaited_once_with(
            "game-1", f"{GameAction.LEAVE}|{user_id}"
        )
        websocket_manager.disconnect.assert_awaited_once_with("game-1", user_id)

    asyncio.run(scenario())


def test_leave_rejects_non_participant() -> None:
    async def scenario() -> None:
        user_id = uuid4()
        game = _game(GameStage.DAY_TALK, (uuid4(),))
        game_service = AsyncMock(spec=GameService)
        game_service.get_game_by_id.return_value = game
        game_manager = _game_manager()
        websocket_manager = AsyncMock(spec=WebSocketNotifier)
        use_case = LeaveGameUseCase(
            game_service, game_manager, websocket_manager
        )

        with pytest.raises(GameParticipantNotFoundError):
            await use_case.execute("game-1", user_id)

        game_manager.set_event.assert_not_awaited()
        websocket_manager.disconnect.assert_not_awaited()

    asyncio.run(scenario())
