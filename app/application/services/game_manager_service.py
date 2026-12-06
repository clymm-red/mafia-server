import random
import asyncio
from uuid import UUID

from domain.enums import (
    Role,
    GameStage,
    GameAction,
    EventSource,
    PlayerStatus,
)
from domain.ports import EventBus, WebSocketNotifier
from domain.errors import (
    DomainError,
    GameAlreadyStartedError,
    UnexpectedGameActionError,
)
from domain.events import (
    VoteCastEvent,
    TalkEndedEvent,
    NightEndedEvent,
    GameStartedEvent,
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
from domain.logging import get_logger
from domain.entities import Game, Player
from domain.exceptions import DomainException
from domain.value_objects import PlayerRef, GamePlayerState
from application.services.bot_service import BotService
from application.services.game_service import GameService
from application.services.game_lock_service import GameLockService
from application.services.commentator_service import CommentatorService


logger = get_logger(f"{__name__}.GameManagerService")


def _to_player_ref(player: Player) -> PlayerRef:
    return PlayerRef(id=player.user.id, username=player.user.username)


def _to_player_state(player: Player) -> GamePlayerState:
    return GamePlayerState(
        id=player.user.id,
        username=player.user.username,
        email=player.user.email,
        is_alive=player.is_alive,
        is_bot=player.user.is_bot,
    )


class GameManagerService:
    """
    Менеджер по управлению активными играми и их хранению
    """

    def __init__(
        self,
        game_service: GameService,
        websocket_manager: WebSocketNotifier,
        commentator: CommentatorService,
        event_bus: EventBus,
        game_lock_service: GameLockService,
        bot_service: BotService,
    ) -> None:
        self._game_service = game_service
        self._websocket_manager = websocket_manager
        self._commentator = commentator
        self._event_bus = event_bus
        self._game_lock_service = game_lock_service
        self._bot_service = bot_service

        self._active_game_loops: dict[str, asyncio.Task] = {}
        """game_id -> game_loop (Task)"""

        self._game_stage_update_listeners: dict[str, asyncio.Event] = {}
        """game_id -> game_update_listener (Event)"""

        self._game_event_listeners: dict[str, asyncio.Queue] = {}
        """game_id -> game_event_listener (Queue)"""

        self._game_night_role_aciton_orders: dict[str, list[Role]] = {}
        """game_id -> game_night_role_aciton_order (list[Role])"""

    async def start_game(self, game: Game) -> None:
        """
        Запускает Game и сохраняет её Game Loop в памяти
        """
        logger.debug(f"start_game {game.id}")
        if game.id in self._active_game_loops:
            raise GameAlreadyStartedError()

        self._game_stage_update_listeners[game.id] = asyncio.Event()
        self._game_event_listeners[game.id] = asyncio.Queue()
        self._game_night_role_aciton_orders[
            game.id
        ] = await self._game_service.get_night_role_action_order()

        await self._event_bus.publish(
            GameStartedEvent(
                lobby_id=game.id,
                text=await self._commentator.comment(
                    "GameStarted",
                    example="Игра началась, начинаетcя распределение ролей",
                ),
            )
        )

        for player in game.players:
            if player.user.is_bot:
                continue
            await self._websocket_manager.set_callback(
                game.id, player.user.id, self.send_game_state
            )
            await self.send_game_state(game.id, player.user.id)

        self._game_stage_update_listeners[game.id].set()

        # создать Task с game loop
        task = asyncio.create_task(self._create_game_loop(game))
        self._active_game_loops[game.id] = task

        task.add_done_callback(
            lambda task: asyncio.create_task(
                self._on_game_loop_done(game.id, task)
            )
        )

    async def wakeup_game_loop(self, game_id: str) -> None:
        logger.debug(f"emit_update_signal {game_id}")
        update_listener = self._game_stage_update_listeners.get(game_id)
        if update_listener:
            update_listener.set()
        else:
            exc = DomainException(
                message=f"can't emit update on {game_id}",
            )
            logger.error(exc)
            logger.exception(exc)
            raise exc

    async def set_event(self, game_id: str, event: str) -> None:
        logger.debug(f"set_event {event} in {game_id}")
        event_listener = self._game_event_listeners.get(game_id)
        logger.debug(f"listeners {event_listener} {event}")
        if event_listener:
            await event_listener.put(event)
        else:
            exc = DomainException(
                message=f"can't create event {event}",
            )
            logger.exception(exc)
            raise exc

    async def _create_game_loop(self, game: Game) -> None:
        logger.debug(f"_create_game_loop {game.id}")

        """
        Создаёт Game Loop
        """
        try:
            while True:
                game = await self._game_service.get_game_by_id(game.id)
                # если игра завершилась
                if await game.check_finish_condition():
                    if not game.winner_team:
                        logger.error("Победитель не установлен")
                        exc = DomainException(
                            message="Победитель не установлен",
                        )
                        logger.exception(exc)
                        raise exc
                    await self._event_bus.publish(
                        GameFinishedEvent(
                            game_id=game.id,
                            source=EventSource.COMMENTATOR,
                            text=await self._commentator.comment(
                                "GameFinished",
                                example=f"Игра окончилась победой \
                                {game.winner_team.value}",
                                extra_data={
                                    "winner_team": game.winner_team.value
                                },
                            ),
                        )
                    )
                    return

                logger.debug(f"game stage: {game.game_stage}")
                stage_update_listener = self._game_stage_update_listeners[
                    game.id
                ]
                try:
                    await asyncio.wait_for(
                        stage_update_listener.wait(), timeout=60 * 60
                    )
                    logger.debug("catch update")
                    stage_update_listener.clear()

                    match game.game_stage:
                        case GameStage.DAY_INTRO:
                            game = await self._game_service.get_game_by_id(
                                game.id
                            )
                            message = f"Знакомство {game.game_stage.value}"

                            await self.announce_new_stage(
                                game.id, GameStage.DAY_INTRO, message
                            )

                            await self.show_roles(game)

                            await self.conduct_day_talk_stage(game.id, 30)

                        case GameStage.NIGHT:
                            game = await self._game_service.get_game_by_id(
                                game.id
                            )
                            message = f"Город засыпаает {game.game_stage.value}"

                            await self.announce_new_stage(
                                game.id, GameStage.NIGHT, message
                            )

                            await self.conduct_night_stage(game.id)

                        case GameStage.DAY_TALK:
                            game = await self._game_service.get_game_by_id(
                                game.id
                            )
                            message = (
                                f"День {game.round_count} Общение "
                                f"{game.game_stage.value}"
                            )
                            await self.announce_new_stage(
                                game.id, GameStage.DAY_TALK, message
                            )

                            await self.conduct_day_talk_stage(game.id)

                        case GameStage.DAY_VOTE:
                            game = await self._game_service.get_game_by_id(
                                game.id
                            )
                            message = (
                                f"День {game.round_count} Голосование "
                                f"{game.game_stage.value}"
                            )
                            await self.announce_new_stage(
                                game.id, GameStage.DAY_VOTE, message
                            )

                            await self.conduct_day_vote_stage(game.id)

                # таймаут если в игре не было активных действий
                except TimeoutError:
                    logger.error("GAMELOOP timeout")
                    raise

        except asyncio.CancelledError as e:
            logger.info(e)
            raise

        except Exception as e:
            logger.error(e)
            logger.exception(e)
            logger.error("G A M E L O O P    E R R O R")
            raise

    async def _on_game_loop_done(
        self, game_id: str, task: asyncio.Task
    ) -> None:
        """
        Обрабатывает конец игры
        """
        logger.info("on gameloop done")
        try:
            if task.cancelled():
                logger.info(f"Game {game_id} was externally cancelled")
            # Проверяем не было ли исключения
            if exc := task.exception():
                if isinstance(exc, TimeoutError):
                    logger.info(f"Game {game_id} was abandoned due to timeout")
                elif isinstance(exc, DomainException):
                    logger.error(f"Game {game_id} domain error: {exc}")
            if task.done():
                logger.info(f"Game {game_id} succesfully finished")

            # Удаляем из активных игр
            logger.info("del game loop")
            self._active_game_loops.pop(game_id, None)
            logger.info("del game loop - DONE")

            logger.info("del update listener")
            self._game_stage_update_listeners.pop(game_id, None)
            logger.info("del update listener - DONE")

            logger.info("del event listener")
            self._game_event_listeners.pop(game_id, None)
            logger.info("del update listener - DONE")

            logger.info("del action order")
            self._game_night_role_aciton_orders.pop(game_id, None)
            logger.info("del action order - DONE")

            logger.info("del game data")
            await self._game_service.delete_game(game_id)
            self._bot_service.forget_game(game_id)
            logger.info("del game data - DONE")

            logger.info(f"Game {game_id} loop successfully cleaned up")
        except Exception as e:
            logger.error("Error on finishing game")
            logger.exception(e)
        finally:
            logger.info(f"Game process {game_id} finished")

    async def _skip_bot_talk(self, game: Game, player: Player) -> None:
        player_ref = _to_player_ref(player)
        await self._event_bus.publish(
            TalkStartedEvent(
                game_id=game.id,
                text=f"Игрок {player.user.username} пропускает обсуждение",
                player=player_ref,
            )
        )
        await self._event_bus.publish(
            TalkEndedEvent(
                game_id=game.id,
                text=f"Ход игрока {player.user.username} завершён",
                player=player_ref,
            )
        )

    async def conduct_day_talk_stage(
        self, game_id: str, talk_timeout: int = 90
    ) -> None:
        """
        Ведение стадии обсуждений
        """
        logger.debug(f"conduct_day_talk_stage {game_id}")

        # получить свежее состояние игры
        game = await self._game_service.get_game_by_id(game_id)
        players_info = [
            f"{player.user.username} {player.is_alive}"
            for player in game.players
        ]
        logger.debug(f"conduct_day_vote_stage: {players_info}")

        # определить порядок речей
        talk_order = await self._get_talk_order(game)
        for i in talk_order:
            if not game.players[i].is_alive:
                continue

            player = game.players[i]
            logger.debug(
                f"talks {player.user.username} "
                f"{player.is_alive} bot {player.user.is_bot}"
            )

            if player.user.is_bot:
                await self._skip_bot_talk(game, player)
                continue

            await self._event_bus.publish(
                TalkStartedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text=f"Говорит игрок {game.players[i].user.username}",
                    text=await self._commentator.comment(
                        "TalkStarted",
                        example=(f"Говорит игрок {player.user.username}"),
                        extra_data={"action_request_type": "speech"},
                    ),
                    player=_to_player_ref(player),
                )
            )
            await self._event_bus.publish(
                GameActionRequestedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    text=await self._commentator.comment(
                        "GameActionRequested",
                        example="Ваша очередь говорить",
                        extra_data={
                            "action_request_type": "speech",
                            "timeout": str(talk_timeout),
                        },
                    ),
                    timeout=talk_timeout,
                    recipients=[player.user.id],
                )
            )
            logger.debug(f"invite sent to {player.user.id}")
            event_listener = self._game_event_listeners[game.id]
            try:
                event, _, _ = await asyncio.wait_for(
                    self.wait_for_event(
                        event_listener=event_listener,
                        expected_event=GameAction.END_TALK,
                    ),
                    timeout=talk_timeout,
                )
                if event == GameAction.LEAVE:
                    await self._game_service.leave_game(game.id, player.user.id)
                    logger.debug(event_listener)

                elif event != GameAction.END_TALK:
                    exc = UnexpectedGameActionError(
                        provided=event,
                        expected=GameAction.END_TALK,
                    )
                    logger.error(exc)
                    raise exc

            except TimeoutError:
                logger.warning(
                    f"Игрок {player.user.username} закончил говорить (timeout)"
                )
            finally:
                await self._event_bus.publish(
                    TalkEndedEvent(
                        game_id=game.id,
                        source=EventSource.COMMENTATOR,
                        # text=(
                        #     f"Игрок {game.players[i].user.username} "
                        #     "закончил говорить"
                        # ),
                        text=await self._commentator.comment(
                            GameAction.END_TALK,
                            example=(
                                f"Игрок {player.user.username} "
                                "закончил говорить"
                            ),
                            extra_data={"player": player.user.username},
                        ),
                        player=_to_player_ref(player),
                    )
                )
        for player in game.players:
            await self._websocket_manager.clear_last_action_request_event(
                game.id, player.user.id
            )
        game = await self._game_service.proceed_next_stage(game.id)
        logger.info(str(game))
        await self.wakeup_game_loop(game.id)

    async def conduct_night_stage(
        self, game_id: str, turn_timeout: int = 120
    ) -> None:
        """
        Ведение ночной стадией игры
        """
        logger.debug(f"conduct_night_stage {game_id}")
        game = await self._game_service.get_game_by_id(game_id)

        player_role_groups = (
            await self._game_service.get_night_action_player_groups(game)
        )
        action_order = self._game_night_role_aciton_orders[game_id]
        mafia_target_id: UUID | None = None
        for role_name in action_order:
            if role_name not in player_role_groups:
                logger.debug(f"{role_name} not in game {game_id}. skiping")
                continue

            # Broadcast message
            await self._event_bus.publish(
                RoleTurnStartedEvent(
                    game_id=game_id,
                    source=EventSource.COMMENTATOR,
                    # text=f"Ход {role_name.value}"
                    text=await self._commentator.comment(
                        "RoleTurnStarted",
                        example=f"{role_name.value} начинает свой ход",
                        extra_data={"role": role_name.value},
                    ),
                )
            )

            player_group = player_role_groups[role_name]
            humans = [actor for actor in player_group if not actor.user.is_bot]
            bots = [actor for actor in player_group if actor.user.is_bot]

            human_target_id: UUID | None = None

            try:
                if humans:
                    # only actors send message
                    await self._event_bus.publish(
                        GameActionRequestedEvent(
                            game_id=game_id,
                            source=EventSource.COMMENTATOR,
                            # text="Выберите свою цель",
                            text=await self._commentator.comment(
                                "GameActionRequested",
                                example="Выберите цель действия",
                                extra_data={"role": role_name.value},
                            ),
                            timeout=turn_timeout,
                            recipients=[actor.user.id for actor in humans],
                        )
                    )

                    event_listener = self._game_event_listeners[game_id]
                    event_data = await asyncio.wait_for(
                        self.wait_for_event(
                            event_listener=event_listener,
                            expected_event=GameAction.ROLE_ACTION,
                        ),
                        timeout=turn_timeout,
                    )
                    (event_type, extra_data, target_id) = event_data

                    if event_type == GameAction.LEAVE and extra_data:
                        await self._game_service.leave_game(
                            game.id, UUID(extra_data)
                        )

                    elif event_type == GameAction.ROLE_ACTION:
                        if target_id:
                            human_target_id = UUID(target_id)
                        if role_name == Role.MAFIA_MEMBER:
                            mafia_target_id = human_target_id
                        if extra_data:
                            await self._event_bus.publish(
                                RoleActionResultSentEvent(
                                    game_id=game_id,
                                    text=f"Результат проверки: {extra_data}",
                                    recipients=[
                                        actor.user.id for actor in humans
                                    ],
                                )
                            )
                            logger.debug(event_listener)

            except TimeoutError:
                logger.debug("RoleAction Timeout")

            finally:
                if bots:
                    mafia_target_id = await self._act_for_bots(
                        game_id=game_id,
                        role_name=role_name,
                        bots=bots,
                        human_target_id=human_target_id,
                        mafia_target_id=mafia_target_id,
                    )

                await self._event_bus.publish(
                    RoleTurnEndedEvent(
                        game_id=game.id,
                        source=EventSource.COMMENTATOR,
                        # text=f"Конец хода {role_name}. {role_name} засыпает"
                        text=await self._commentator.comment(
                            "RoleTurnEnded",
                            example=(
                                f"{role_name} завершил свой ход и засыпает"
                            ),
                            extra_data={"role": role_name},
                        ),
                    )
                )

        async with self._game_lock_service.acquire(game_id):
            game = await self._game_service.get_game_by_id(game_id)
            died_players = await game.resolve_night_stage()
            game = await self._game_service.save_game(game)
        if died_players:
            died_usernames = ", ".join(
                player.user.username for player in died_players
            )
            text = f"Ночью из игры выбыли: {died_usernames}"
        else:
            text = "Ночью никто не выбыл"
        dead_players_info = [_to_player_ref(player) for player in died_players]
        await self._event_bus.publish(
            NightEndedEvent(
                game_id=game.id,
                source=EventSource.COMMENTATOR,
                text=await self._commentator.comment(
                    "NightEnded",
                    example=text,
                ),
                dead_players=dead_players_info,
            )
        )

        await self._event_bus.publish(
            NightEndedEvent(
                game_id=game.id,
                source=EventSource.COMMENTATOR,
                # text="Вы выбыли этой ночью",
                text=await self._commentator.comment(
                    "NightEnded",
                    example="Вы выбыли этой ночью",
                ),
                dead_players=dead_players_info,
                recipients=[
                    player.user.id
                    for player in died_players
                    if not player.user.is_bot
                ],
            )
        )
        game = await self._game_service.proceed_next_stage(game.id)

        players_info = [
            f"{player.user.username}   {player.is_alive}   {player.status_list}"
            for player in game.players
        ]
        logger.debug(f"after night {players_info}")
        logger.info(str(game))
        await self.wakeup_game_loop(game.id)

    async def _act_for_bots(
        self,
        game_id: str,
        role_name: Role,
        bots: list[Player],
        human_target_id: UUID | None,
        mafia_target_id: UUID | None,
    ) -> UUID | None:
        """Выполняет ночные действия ботов одной ролевой группы."""
        game = await self._game_service.get_game_by_id(game_id)

        target_player: Player | None = None
        preferred_id = mafia_target_id or human_target_id
        if role_name in (Role.MAFIA_MEMBER, Role.MAFIA_DON):
            if preferred_id is not None:
                target_player = next(
                    (
                        player
                        for player in game.players
                        if player.user.id == preferred_id
                    ),
                    None,
                )

        if target_player is None:
            target_player = await self._bot_service.choose_night_target(
                game, bots[0]
            )
        if target_player is None:
            return mafia_target_id

        for bot in bots:
            try:
                result = await self._game_service.process_role_action(
                    bot.user.id, game_id, target_player.user.id
                )
            except DomainError as exc:
                logger.warning(
                    f"Бот {bot.user.username} не смог совершить действие: {exc}"
                )
                continue

            if isinstance(result, bool):
                verdict = "мафия" if result else "не мафия"
                self._bot_service.remember(
                    game_id,
                    bot.user.id,
                    f"Проверка {target_player.user.username}: {verdict}",
                )

        if role_name == Role.MAFIA_MEMBER:
            return target_player.user.id
        return mafia_target_id

    async def conduct_day_vote_stage(
        self,
        game_id: str,
        vote_timeout: int = 90,
        second_stage_candidates: list[Player] | None = None,
    ) -> None:
        """
        Ведение стадии голосования
        """
        logger.debug(f"conduct_day_vote_stage {game_id}")

        game = await self._game_service.get_game_by_id(game_id)
        players_info = [
            f"{player.user.username} {player.is_alive}"
            for player in game.players
        ]
        logger.debug(f"conduct_day_vote_stage: {players_info}")
        candidate_ids: set[UUID] | None = None
        if second_stage_candidates:
            candidate_ids = {
                player.user.id for player in second_stage_candidates
            }

        vote_order = await self._get_talk_order(game)
        for i in vote_order:
            if candidate_ids:
                self._mark_untargetable(game, candidate_ids)

            player = game.players[i]
            if not player.is_alive or player[PlayerStatus.DISABLED_PREV]:
                continue

            # отправить всем
            await self._event_bus.publish(
                VoteStartedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text=f"Голосует игрок {player.user.username}",
                    text=await self._commentator.comment(
                        "VoteStarted",
                        example=f"Голосует игрок {player.user.username}",
                        extra_data={
                            "player": player.user.username,
                        },
                    ),
                    player=_to_player_ref(player),
                )
            )

            if player.user.is_bot:
                target = await self._bot_service.choose_vote_target(
                    game, player
                )
                if target is None:
                    logger.warning(
                        f"Бот {player.user.username} не выбрал цель голосования"
                    )
                    continue

                try:
                    game = await self._game_service.process_vote(
                        player.user.id, game.id, target.user.id
                    )
                except DomainError as exc:
                    logger.warning(
                        f"Бот {player.user.username} не смог проголосовать: "
                        f"{exc}"
                    )
                    continue

                await self._event_bus.publish(
                    VoteCastEvent(
                        game_id=game.id,
                        text=(
                            f"Игрок {player.user.username} проголосовал за "
                            f"{target.user.username}"
                        ),
                        player=_to_player_ref(player),
                        target=_to_player_ref(target),
                    )
                )
                continue

            # отправить персонально
            await self._event_bus.publish(
                GameActionRequestedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text=,
                    text=await self._commentator.comment(
                        "GameActionRequested",
                        example="Ваша очередь голосовать",
                        extra_data={"game_stage": GameStage.DAY_VOTE},
                    ),
                    timeout=vote_timeout,
                    recipients=[player.user.id],
                )
            )

            # ождидать голос
            event_listener = self._game_event_listeners[game.id]
            candidate_id: UUID | None = None
            try:
                (event_type, target_id, _) = await asyncio.wait_for(
                    self.wait_for_event(
                        event_listener=event_listener,
                        expected_event=GameAction.VOTE,
                    ),
                    timeout=vote_timeout,
                )
                if event_type == GameAction.LEAVE:
                    await self._game_service.leave_game(game.id, player.user.id)
                    continue

                if target_id:
                    candidate_id = UUID(target_id)

                logger.debug(event_listener)

            # таймаут хода
            except TimeoutError:
                logger.warning(
                    f"Игрок {player.user.username} закончил "
                    "голосовать (timeout)"
                )
                possible_targets = [
                    candidate
                    for candidate in game.players
                    if (
                        candidate.is_alive
                        and not candidate[PlayerStatus.UNTARGETABLE]
                        and candidate.user.id != player.user.id
                    )
                ]

                if not possible_targets:
                    continue

                random_target = random.choice(possible_targets)
                candidate_id = random_target.user.id
                async with self._game_lock_service.acquire(game.id):
                    game = await self._game_service.get_game_by_id(game.id)
                    await game.process_vote(
                        player.user.id, random_target.user.id
                    )
                    game = await self._game_service.save_game(game)

            except AttributeError:
                continue

            if candidate_id is None:
                continue

            text = ""
            voted_candidate = None
            for candidate in game.players:
                if candidate.user.id == candidate_id:
                    voted_candidate = candidate
                    text = (
                        f"Игрок {player.user.username} проголосовал за "
                        f"{candidate.user.username}"
                    )

                    break

            if voted_candidate is None:
                continue

            await self._event_bus.publish(
                VoteCastEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    text=await self._commentator.comment(
                        GameAction.VOTE,
                        example=text,
                    ),
                    player=_to_player_ref(player),
                    target=_to_player_ref(voted_candidate),
                )
            )

        game = await self._game_service.get_game_by_id(game.id)
        most_voted = await self._game_service.get_most_voted_players(game)
        most_voted_names = ", ".join(
            player.user.username for player in most_voted
        )

        await self._event_bus.publish(
            VoteCandidatesAnnouncedEvent(
                game_id=game.id,
                source=EventSource.COMMENTATOR,
                # text=f"Кандидаты на выбытие: {most_voted_names}",
                text=await self._commentator.comment(
                    "VoteCandidatesAnnounced",
                    example=f"Кандидаты на выбытие: {most_voted_names}",
                ),
                candidates=[_to_player_ref(player) for player in most_voted],
            )
        )

        if len(most_voted) > 1 and not second_stage_candidates:
            await self.announce_new_stage(
                game.id,
                GameStage.DAY_VOTE,
                f"День {game.round_count} Голосование "
                f"{game.game_stage.value} Второй этап",
            )
            async with self._game_lock_service.acquire(game.id):
                game = await self._game_service.get_game_by_id(game.id)
                await game.clear_players_votes()
                await self._game_service.save_game(game)
            await self.conduct_day_vote_stage(game.id, vote_timeout, most_voted)

        elif len(most_voted) > 1 and second_stage_candidates:
            await self._event_bus.publish(
                LynchSkippedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text="Город не определился с кандидатом на выбытие"
                    text=await self._commentator.comment(
                        "LynchSkipped",
                        example=(
                            "Город не определился с кандидатом на выбытие"
                        ),
                    ),
                )
            )
        else:
            async with self._game_lock_service.acquire(game.id):
                game = await self._game_service.get_game_by_id(game.id)
                lynched_player = await game.resolve_voting_stage()
                game = await self._game_service.save_game(game)
            lynched_player_ref = _to_player_ref(lynched_player)
            await self._event_bus.publish(
                PlayerLynchedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text=f"Игрок {lynched_player.user.username} выбыл"
                    text=await self._commentator.comment(
                        "PlayerLynched",
                        example=(
                            f"Игрок {lynched_player.user.username} "
                            "выбыл из игры"
                        ),
                        extra_data={
                            "lynched_player": lynched_player.user.username,
                        },
                    ),
                    player=lynched_player_ref,
                )
            )

            await self._event_bus.publish(
                PlayerLynchedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text="Вы выбыли из игры"
                    text=await self._commentator.comment(
                        "PlayerLynched",
                        example="Вы выбыли из игры",
                    ),
                    player=lynched_player_ref,
                    recipients=[lynched_player.user.id]
                    if not lynched_player.user.is_bot
                    else [],
                )
            )

        game = await self._game_service.proceed_next_stage(game.id)
        logger.info(str(game))
        await self.wakeup_game_loop(game.id)

    async def show_roles(self, game: Game) -> None:
        for player in game.players:
            if player.user.is_bot:
                continue
            await self._event_bus.publish(
                RoleReceivedEvent(
                    game_id=game.id,
                    source=EventSource.COMMENTATOR,
                    # text=f"Вам досталась роль {player.role.role_name}",
                    text=await self._commentator.comment(
                        "RoleReceived",
                        example=(f"Вам досталась роль {player.role.role_name}"),
                        extra_data={
                            "given_role": player.role.role_name,
                        },
                    ),
                    role=player.role.role_name,
                    recipients=[player.user.id],
                )
            )

    async def announce_new_stage(
        self, game_id: str, new_stage: GameStage, message: str
    ) -> None:
        await self._event_bus.publish(
            StageChangedEvent(
                game_id=game_id, new_stage=new_stage, text=message
            )
        )

    @staticmethod
    def _mark_untargetable(game: Game, candidate_ids: set[UUID]) -> None:
        for player in game.players:
            if (
                player.is_alive
                and player.user.id not in candidate_ids
                and not player[PlayerStatus.UNTARGETABLE]
            ):
                player += PlayerStatus.UNTARGETABLE

    async def _get_talk_order(self, game: Game) -> list[int]:
        logger.debug("_get_talk_order")
        default_talk_order = list(range(len(game.players)))
        talk_order = (
            default_talk_order[int(game.round_count) :]
            + default_talk_order[: int(game.round_count)]
        )
        return talk_order

    async def wait_for_event(
        self,
        event_listener: asyncio.Queue,
        expected_event: GameAction,
    ) -> tuple[GameAction, str | None, str | None]:
        while True:
            event_message: str = await event_listener.get()
            try:
                extra_info = None
                extra_info_2 = None
                event_parts = event_message.split("|")
                action_type = event_parts[0]
                if len(event_parts) > 1 and event_parts[1]:
                    extra_info = event_parts[1]
                if len(event_parts) > 2 and event_parts[2]:
                    extra_info_2 = event_parts[2]

                if action_type in (
                    GameAction.LEAVE,
                    expected_event,
                ):
                    return (
                        GameAction(action_type),
                        extra_info,
                        extra_info_2,
                    )
                else:
                    continue
            finally:
                event_listener.task_done()

    async def send_game_state(self, game_id: str, user_id: UUID) -> None:
        game = await self._game_service.get_game_by_id(game_id)
        admin_player = next(
            (
                player
                for player in game.players
                if player.user.id == game.admin.id
            ),
            None,
        )
        assigned_player = next(
            (player for player in game.players if player.user.id == user_id),
            None,
        )

        if assigned_player is None or admin_player is None:
            return

        await self._event_bus.publish(
            GameStateSentEvent(
                game_id=game.id,
                recipients=[user_id],
                admin=_to_player_state(admin_player),
                players=[_to_player_state(player) for player in game.players],
                start_date=game.start_date,
                finish_date=game.finish_date,
                game_stage=game.game_stage,
                game_status=game.game_status,
                round_count=game.round_count,
                winner_team=game.winner_team,
                assigned_role=assigned_player.role.role_name,
            )
        )
