import json
import random
import asyncio
from uuid import UUID

from domain.enums import Role, Team, PlayerStatus
from domain.ports import BotLLMClient
from domain.logging import get_logger
from domain.entities import Game, Player


logger = get_logger(f"{__name__}.BotService")


class BotService:
    """Принимает решения за ботов и хранит их заметки в рамках игры."""

    _LLM_TIMEOUT = 10
    _MAX_NOTES = 20

    def __init__(self, llm_client: BotLLMClient) -> None:
        self._llm_client = llm_client
        self._notes: dict[str, dict[UUID, list[str]]] = {}

    async def choose_vote_target(
        self, game: Game, bot: Player
    ) -> Player | None:
        targets = self._vote_targets(game, bot)
        return await self._choose_target(game, bot, targets, "vote")

    async def choose_night_target(
        self, game: Game, bot: Player
    ) -> Player | None:
        targets = self._night_targets(game, bot)
        return await self._choose_target(game, bot, targets, "night")

    def remember(self, game_id: str, bot_id: UUID, note: str) -> None:
        game_notes = self._notes.setdefault(game_id, {})
        notes = game_notes.setdefault(bot_id, [])
        notes.append(note)
        if len(notes) > self._MAX_NOTES:
            notes.pop(0)

    def notes(self, game_id: str, bot_id: UUID) -> list[str]:
        return list(self._notes.get(game_id, {}).get(bot_id, []))

    def forget_game(self, game_id: str) -> None:
        self._notes.pop(game_id, None)

    async def _choose_target(
        self,
        game: Game,
        bot: Player,
        targets: list[Player],
        purpose: str,
    ) -> Player | None:
        if not targets:
            return None

        fallback = self._fallback_target(bot, targets)
        try:
            answer = await asyncio.wait_for(
                self._llm_client.complete(
                    self._system_prompt(bot, purpose),
                    self._user_prompt(game, bot, targets),
                ),
                timeout=self._LLM_TIMEOUT,
            )
        except Exception as exc:
            logger.warning(
                f"Bot {bot.user.username} failed to make a decision: {exc}"
            )
            return fallback

        return self._parse_target(answer, targets) or fallback

    @staticmethod
    def _vote_targets(game: Game, bot: Player) -> list[Player]:
        return [
            player
            for player in game.players
            if player.is_alive
            and player.user.id != bot.user.id
            and not player[PlayerStatus.DISABLED_PREV]
            and not player[PlayerStatus.UNTARGETABLE]
        ]

    @staticmethod
    def _night_targets(game: Game, bot: Player) -> list[Player]:
        role = bot.role.role_name
        if role == Role.CITIZEN:
            return []

        teammate_ids = set()
        if bot.role.team == Team.MAFIA_TEAM:
            teammate_ids = {
                player.user.id
                for player in game.players
                if player.role.team == Team.MAFIA_TEAM
                and player.user.id != bot.user.id
            }

        targets: list[Player] = []
        for player in game.players:
            if not player.is_alive:
                continue
            if player.user.id in teammate_ids:
                continue
            if role == Role.DOCTOR:
                if player[PlayerStatus.HEALED_PREV]:
                    continue
            elif role == Role.PROSTITUTE:
                if (
                    player.user.id == bot.user.id
                    or player[PlayerStatus.DISABLED_PREV]
                ):
                    continue
            elif player.user.id == bot.user.id:
                continue
            targets.append(player)
        return targets

    def _system_prompt(self, bot: Player, purpose: str) -> str:
        action = (
            "выбери, за кого голосовать"
            if purpose == "vote"
            else "выбери цель ночного действия"
        )
        hint = self._role_hint(bot.role.role_name)
        return (
            "Ты — игрок в социальную игру Мафия. "
            f"Твоя роль: {bot.role.role_name.value}. "
            f"Твоя команда: {bot.role.team.value}. "
            f"Твоя задача — {action}. {hint} "
            "Выбирай только из списка legalTargets. "
            "Не раскрывай свою роль в ответе. "
            'Ответь строго JSON без пояснений: {"targetId": "<id>"}.'
        )

    @staticmethod
    def _role_hint(role: Role) -> str:
        match role:
            case Role.DOCTOR:
                return (
                    "Ты лечишь игроков и не можешь лечить одного и того же "
                    "игрока две ночи подряд."
                )
            case Role.SHERIFF:
                return "Ты ищешь мафию и можешь проверять подозрительных."
            case Role.PROSTITUTE:
                return "Ты блокируешь подозрительных игроков на ночь."
            case Role.MAFIA_MEMBER | Role.MAFIA_DON:
                return (
                    "Ты играешь за мафию: не выбирай своих напарников, "
                    "убивай мирных жителей и притворяйся своим."
                )
            case Role.MANIAC:
                return "Ты играешь за себя и устраняешь любого игрока."
            case _:
                return "Ты играешь за мирных жителей и ищешь мафию."

    def _user_prompt(
        self, game: Game, bot: Player, targets: list[Player]
    ) -> str:
        teammates = [
            str(player.user.username)
            for player in game.players
            if player.user.id != bot.user.id
            and player.role.team == Team.MAFIA_TEAM
            and bot.role.team == Team.MAFIA_TEAM
        ]
        state = {
            "stage": game.game_stage.value,
            "round": game.round_count,
            "you": {
                "id": str(bot.user.id),
                "name": str(bot.user.username),
                "role": bot.role.role_name.value,
                "team": bot.role.team.value,
                "teammates": teammates,
            },
            "players": [
                {
                    "id": str(player.user.id),
                    "name": str(player.user.username),
                    "alive": player.is_alive,
                    "votes": player.votes_count,
                }
                for player in game.players
            ],
            "legalTargets": [
                {"id": str(player.user.id), "name": str(player.user.username)}
                for player in targets
            ],
            "memory": self.notes(game.id, bot.user.id),
        }
        return json.dumps(state, ensure_ascii=False)

    @staticmethod
    def _parse_target(
        answer: str | None, targets: list[Player]
    ) -> Player | None:
        if not answer:
            return None

        text = answer.strip()
        if text.startswith("```"):
            text = text.strip("`").removeprefix("json").strip()

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}")
            if start == -1 or end == -1:
                return None
            try:
                data = json.loads(text[start : end + 1])
            except json.JSONDecodeError:
                return None

        if not isinstance(data, dict):
            return None

        target_id = data.get("targetId")
        if not target_id:
            return None

        for target in targets:
            if str(target.user.id) == str(target_id):
                return target
            if str(target.user.username) == str(target_id):
                return target
        return None

    @staticmethod
    def _fallback_target(bot: Player, targets: list[Player]) -> Player:
        if bot.role.team == Team.MAFIA_TEAM:
            outsiders = [
                target
                for target in targets
                if target.role.team != Team.MAFIA_TEAM
            ]
            if outsiders:
                return random.choice(outsiders)
        return random.choice(targets)
