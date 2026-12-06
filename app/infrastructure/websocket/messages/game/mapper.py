from typing import assert_never

from domain.events import (
    VoteCastEvent,
    TalkEndedEvent,
    GameDomainEvent,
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
from domain.value_objects import GamePlayerState
from infrastructure.websocket.messages.game import (
    GameMessage,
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
from infrastructure.websocket.messages.game.game_state_sent import (
    GamePlayerPayload,
)
from infrastructure.websocket.messages.game.vote_candidates_announced import (
    VoteCandidatesAnnouncedPlayerPayload,
)


def _to_player_payload(state: GamePlayerState) -> GamePlayerPayload:
    return GamePlayerPayload(
        id=state.id,
        name=state.username,
        email=state.email,
        is_alive=state.is_alive,
        is_bot=state.is_bot,
    )


def to_game_message(event: GameDomainEvent) -> GameMessage:
    """Преобразует доменное событие игры в WebSocket-сообщение."""

    return _map_game_event(event).model_copy(update={"source": event.source})


def _map_game_event(event: GameDomainEvent) -> GameMessage:
    match event:
        case GameFinishedEvent():
            return GameFinishedMessage.create(text=event.text)
        case TalkStartedEvent():
            return TalkStartedMessage.create(
                text=event.text,
                player=TalkStartedPlayerPayload(
                    id=event.player.id, name=event.player.username
                ),
            )
        case TalkEndedEvent():
            return TalkEndedMessage.create(
                text=event.text,
                player=TalkEndedPlayerPayload(
                    id=event.player.id, name=event.player.username
                ),
            )
        case GameActionRequestedEvent():
            return GameActionRequestedMessage.create(
                text=event.text, timeout=event.timeout
            )
        case RoleTurnStartedEvent():
            return RoleTurnStartedMessage.create(text=event.text)
        case RoleTurnEndedEvent():
            return RoleTurnEndedMessage.create(text=event.text)
        case RoleActionResultSentEvent():
            return RoleActionResultSentMessage.create(text=event.text)
        case NightEndedEvent():
            return NightEndedMessage.create(
                text=event.text,
                dead_players=[
                    NightEndedPlayerPayload(id=player.id, name=player.username)
                    for player in event.dead_players
                ],
            )
        case VoteStartedEvent():
            return VoteStartedMessage.create(
                text=event.text,
                player=VoteStartedPlayerPayload(
                    id=event.player.id, name=event.player.username
                ),
            )
        case VoteCastEvent():
            return VoteCastMessage.create(
                text=event.text,
                player=VoteCastPlayerPayload(
                    id=event.player.id, name=event.player.username
                ),
                target=VoteCastPlayerPayload(
                    id=event.target.id, name=event.target.username
                ),
            )
        case VoteCandidatesAnnouncedEvent():
            return VoteCandidatesAnnouncedMessage.create(
                text=event.text,
                candidates=[
                    VoteCandidatesAnnouncedPlayerPayload(
                        id=player.id, name=player.username
                    )
                    for player in event.candidates
                ],
            )
        case LynchSkippedEvent():
            return LynchSkippedMessage.create(text=event.text)
        case PlayerLynchedEvent():
            return PlayerLynchedMessage.create(
                text=event.text,
                player=PlayerLynchedPlayerPayload(
                    id=event.player.id, name=event.player.username
                ),
            )
        case RoleReceivedEvent():
            return RoleReceivedMessage.create(text=event.text, role=event.role)
        case StageChangedEvent():
            return StageChangedMessage.create(
                new_stage=event.new_stage, text=event.text
            )
        case GameStateSentEvent():
            return GameStateSentMessage.create(
                id=event.game_id,
                players=[
                    _to_player_payload(player) for player in event.players
                ],
                admin=_to_player_payload(event.admin),
                start_date=event.start_date,
                assigned_role=event.assigned_role,
                winner_team=event.winner_team,
                game_status=event.game_status,
                game_stage=event.game_stage,
                finish_date=event.finish_date,
                round_count=event.round_count,
            )
        case _ as unreachable:
            assert_never(unreachable)
