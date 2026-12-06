import json
import asyncio
from uuid import UUID, uuid4
from unittest.mock import AsyncMock

from domain.enums import PlayerStatus
from domain.ports import BotLLMClient
from domain.entities import Game, User, Player
from domain.exceptions import LLMException
from domain.value_objects import Email, Username
from domain.entities.player import (
    Doctor,
    Citizen,
    Sheriff,
    BaseRole,
    Prostitute,
    MafiaMember,
)
from application.services.bot_service import BotService


def _player(
    name: str,
    role: BaseRole,
    user_id: UUID | None = None,
    is_alive: bool = True,
    statuses: list[PlayerStatus] | None = None,
) -> Player:
    user = User(
        id=user_id or uuid4(),
        username=Username(name),
        email=Email(f"{name.lower()}@example.com"),
        hashed_password="",
        is_bot=True,
    )
    return Player(
        user=user,
        role=role,
        status_list=statuses or [],
        is_alive=is_alive,
    )


def _game(players: list[Player]) -> Game:
    return Game(id="game-1", players=players, admin=players[0].user)


def test_choose_vote_target_uses_llm_answer() -> None:
    async def scenario() -> None:
        bot = _player("Bot", Citizen())
        human = _player("Human", Citizen())
        other = _player("Other", Citizen())
        game = _game([bot, human, other])

        llm_client = AsyncMock(spec=BotLLMClient)
        llm_client.complete.return_value = json.dumps(
            {"targetId": str(other.user.id)}
        )
        service = BotService(llm_client)

        target = await service.choose_vote_target(game, bot)

        assert target is not None
        assert target.user.id == other.user.id

    asyncio.run(scenario())


def test_choose_vote_target_falls_back_on_invalid_answer() -> None:
    async def scenario() -> None:
        bot = _player("Bot", Citizen())
        human = _player("Human", Citizen())
        other = _player("Other", Citizen())
        game = _game([bot, human, other])
        legal_ids = {human.user.id, other.user.id}

        llm_client = AsyncMock(spec=BotLLMClient)
        llm_client.complete.return_value = "не json"
        service = BotService(llm_client)

        target = await service.choose_vote_target(game, bot)

        assert target is not None
        assert target.user.id in legal_ids

    asyncio.run(scenario())


def test_choose_vote_target_falls_back_on_llm_error() -> None:
    async def scenario() -> None:
        bot = _player("Bot", Citizen())
        human = _player("Human", Citizen())
        game = _game([bot, human])

        llm_client = AsyncMock(spec=BotLLMClient)
        llm_client.complete.side_effect = LLMException()
        service = BotService(llm_client)

        target = await service.choose_vote_target(game, bot)

        assert target is not None
        assert target.user.id == human.user.id

    asyncio.run(scenario())


def test_vote_targets_exclude_dead_disabled_and_self() -> None:
    async def scenario() -> None:
        bot = _player("Bot", Citizen())
        disabled = _player(
            "Disabled",
            Citizen(),
            statuses=[PlayerStatus.DISABLED_PREV],
        )
        untargetable = _player(
            "Untargetable",
            Citizen(),
            statuses=[PlayerStatus.UNTARGETABLE],
        )
        dead = _player("Dead", Citizen(), is_alive=False)
        alive = _player("Alive", Citizen())
        game = _game([bot, disabled, untargetable, dead, alive])

        llm_client = AsyncMock(spec=BotLLMClient)
        llm_client.complete.return_value = json.dumps(
            {"targetId": str(alive.user.id)}
        )
        service = BotService(llm_client)

        targets = service._vote_targets(game, bot)

        assert [target.user.id for target in targets] == [alive.user.id]

    asyncio.run(scenario())


def test_mafia_night_targets_exclude_teammates() -> None:
    async def scenario() -> None:
        bot = _player("Bot", MafiaMember())
        teammate = _player("Teammate", MafiaMember())
        citizen = _player("Citizen", Citizen())
        game = _game([bot, teammate, citizen])

        llm_client = AsyncMock(spec=BotLLMClient)
        llm_client.complete.return_value = json.dumps(
            {"targetId": str(teammate.user.id)}
        )
        service = BotService(llm_client)

        target = await service.choose_night_target(game, bot)

        assert target is not None
        assert target.user.id == citizen.user.id

    asyncio.run(scenario())


def test_night_targets_follow_role_rules() -> None:
    async def scenario() -> None:
        doctor = _player("Doctor", Doctor())
        healed = _player(
            "Healed",
            Citizen(),
            statuses=[PlayerStatus.HEALED_PREV],
        )
        citizen = _player("Citizen", Citizen())
        game = _game([doctor, healed, citizen])

        llm_client = AsyncMock(spec=BotLLMClient)
        service = BotService(llm_client)

        targets = service._night_targets(game, doctor)

        assert [target.user.id for target in targets] == [
            doctor.user.id,
            citizen.user.id,
        ]

        prostitute = _player("Prostitute", Prostitute())
        blocked = _player(
            "Blocked",
            Citizen(),
            statuses=[PlayerStatus.DISABLED_PREV],
        )
        game = _game([prostitute, blocked, citizen])
        targets = service._night_targets(game, prostitute)

        assert [target.user.id for target in targets] == [citizen.user.id]

    asyncio.run(scenario())


def test_notes_are_added_to_prompt_and_forgotten() -> None:
    async def scenario() -> None:
        bot = _player("Bot", Sheriff())
        citizen = _player("Citizen", Citizen())
        game = _game([bot, citizen])

        llm_client = AsyncMock(spec=BotLLMClient)
        llm_client.complete.return_value = json.dumps(
            {"targetId": str(citizen.user.id)}
        )
        service = BotService(llm_client)
        service.remember(game.id, bot.user.id, "Проверка Citizen: мафия")

        await service.choose_night_target(game, bot)

        prompt = llm_client.complete.await_args.args[1]
        assert "Проверка Citizen: мафия" in prompt

        service.forget_game(game.id)
        assert service.notes(game.id, bot.user.id) == []

    asyncio.run(scenario())
