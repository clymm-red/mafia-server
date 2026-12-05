# AGENTS.md

Guidance for AI coding agents working on the Mafia game backend.

## Project snapshot

- Backend for a social-deduction game (Mafia). The frontend lives in a
  separate repository: <https://github.com/decisivestrike/mafia-client>.
- Python 3.14, FastAPI, Dishka (DI), SQLAlchemy 2 async + asyncpg, Redis,
  S3-compatible storage (RustFS), JWT, WebSocket.
- `docs/API_CONTRACT.md` is the source of truth for the WebSocket contract.
- `bruno/` contains a manual HTTP collection used during development.

## Commands

```bash
uv sync                      # install dependencies
make dev                     # uv run uvicorn main:app --app-dir app --reload
make lint                    # uv run ruff check .
make fmt                     # uv run ruff format .
make typecheck               # uv run ty check
make fix                     # ruff check --fix + ruff format
make test                    # uv run pytest
make all                     # typecheck + lint + fmt (does NOT run tests)
```

Notes:

- Makefile targets start with `-`, so a failing step does not stop the run.
  Always inspect the output instead of trusting the exit code.
- Infrastructure: `docker compose --profile db up -d` starts Postgres, Redis
  and RustFS; `--profile all` starts the full stack including the backend.
- A `.env` file is required to run the app and integration tests. Settings are
  declared in `app/infrastructure/environment/environment.py` (`POSTGRES_*`,
  `REDIS_URL`, `JWT_*`, `RUSTFS_*`, `DEBUG`). Never commit `.env`. Settings
  load lazily, so importing the app does not read `.env`.
- `tests/unit` does not need infrastructure or `.env`: dependencies are
  replaced through the `container_factory` fixture (Dishka mock providers).
- `tests/integration` needs Postgres, Redis and RustFS running: the FastAPI
  lifespan creates the tables and ensures the S3 bucket. There is no Alembic;
  the schema is created by `create_tables()` on startup.

## Architecture: Clean Architecture + DDD

### Dependency rule

```text
presentation ──▶ application ──▶ domain
                     ▲
infrastructure ──────┘  (implements ports declared by inner layers)
```

- Inner layers must not import outer layers.
- `domain` must not know about FastAPI, Pydantic, SQLAlchemy, Redis, S3, HTTP
  or WebSocket.
- `application` coordinates use cases and depends only on the domain and on
  ports.
- `infrastructure` implements ports and knows about technologies.
- `presentation` translates external requests into use-case calls.
- `app/main.py` is the composition root: it builds the Dishka container,
  registers providers and routers, and maps exceptions to HTTP responses.

### Layers

| Layer              | Components                                                                                  | Responsibility                                              |
| ------------------ | ------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| **Domain**         | Entities, Value Objects, Domain Services, Domain Exceptions, Ports (Interfaces)             | Business rules and invariants; no technical details         |
| **Application**    | Use Cases, Application Services, Mappers                                                    | Scenario orchestration, transaction boundaries, DTO mapping |
| **Infrastructure** | Repository implementations, Redis/S3/JWT/WebSocket/logging adapters, DI providers           | Implement ports; integrate with external systems            |
| **Presentation**   | HTTP/WS controllers and routers, request/response DTOs, exception mapping, composition root | Delivery layer and input validation                         |

### DDD map

- Aggregates:
  - `Game` — aggregate root: players, stage, votes, winner and finish
    conditions.
  - `Lobby` — aggregate root: admin, participants, capacity.
  - `User` — aggregate root for identity and profile data.
- Entity inside an aggregate: `Player` (a user's in-game state and role).
- Domain objects: the `BaseRole` hierarchy (`Citizen`, `Doctor`, `MafiaMember`,
  `MafiaDon`, `Sheriff`, `Prostitute`, `Maniac`).
- Domain services: `RoleDistributionService`, `VoteConductorService`.
- Value objects (`domain/value_objects/`): `Username`, `Email`, `RoleSet`.
- Enums live one-per-file in `domain/enums/`, exceptions one-per-file in
  `domain/exceptions/`; both packages re-export their names in `__init__.py`.

### Ubiquitous language

| Term   | Meaning                                                       |
| ------ | ------------------------------------------------------------- |
| Lobby  | Pre-game room where players gather before the game starts     |
| Game   | A running match with a stage loop and win conditions          |
| Player | A user's participation in a game, including role and statuses |
| Role   | A game role with team and night action                        |
| Team   | `CitizenTeam`, `MafiaTeam`, `Neutral`                         |
| Stage  | `DayIntro`, `DayTalk`, `DayVote`, `Night`                     |
| Action | Client intent: `Vote`, `RoleAction`, `EndTalk`, `Leave`       |

### Ports

New repositories and external clients must be declared as an `ABC` with
`@abstractmethod` in `domain` and implemented in `infrastructure`. Application
services and use cases depend on the port, never on the concrete adapter.

```python
# domain/ports/lobby_repository.py
from abc import ABC, abstractmethod
from uuid import UUID

from domain.entities.lobby import Lobby


class LobbyRepository(ABC):
    @abstractmethod
    async def get_lobby_by_id(self, lobby_id: str) -> Lobby | None: ...

    @abstractmethod
    async def add_participant(
        self, lobby_id: str, user_id: UUID
    ) -> tuple[Lobby, bool]: ...
```

```python
# infrastructure/redis/repositories/lobby_repository.py
class RedisLobbyRepository(LobbyRepository): ...
```

Application services and use cases depend on ports; concrete adapters are
selected only in `infrastructure/providers.py` (and the composition root).
Tests replace ports through the `container_factory` fixture.

### DTOs and mappers

- DTOs live on the boundaries (`presentation`, and `application` when needed),
  never in `domain`.
- Domain entities must not leak outside; map them to DTOs in mappers or
  response factories.
- Pydantic models are boundary/persistence models, not domain models.

### Composition and DI

- Dishka providers are split by layer: `application/providers.py`
  (`ApplicationProvider` and `DomainProvider`), `infrastructure/providers.py`
  and `presentation/providers.py`.
- Use `@inject` on endpoints and `FromDishka[T]` for dependencies.
- `Scope.APP` — long-lived singletons (containers, managers, factories);
  `Scope.REQUEST` — services, repositories, sessions.
- Long-running game loops live in `GameManagerService`. They keep tasks,
  queues and events in memory, so state is per-process and the app is not
  horizontally scalable as-is.
- `GameLockService` serializes read-modify-save operations per `game_id`
  inside one process; it does not provide cross-process locking.

### Current deviations (tech debt)

The code does not yet fully follow the dependency rule:

- Factories and `LobbyExpiryListener` accept raw Redis/S3 clients instead of
  ports.

Do not add new outward dependencies. When touching these files, prefer moving
toward ports, but do not perform opportunistic refactors without agreement.

## WebSocket protocol

- Endpoint: `/rooms/{room_id}`.
- Authentication: `Authorization: Bearer <token>` header, or the
  `authorization` query parameter as a fallback.
- The socket is server-to-client only: there is no incoming envelope. Player
  actions are HTTP requests.
- Outgoing envelope: `topic`, `event`, `timestamp`, `payload`.
- `topic` is a plain string literal (`"Lobby"` or `"Game"`); there is no
  `Topic` enum.
- Message classes inherit from `LobbyMessage` or `GameMessage`; `event` is a
  computed field equal to the class name without the `Message` suffix.
- Event names are nouns followed by a past-tense verb, e.g. `UserJoined`,
  `GameStateSent`.
- `timestamp` is optional and defaults to the current time.
- JSON is camelCase (`alias_generator=to_camel`) and unknown fields are
  forbidden on messages.

Message classes live under `app/infrastructure/websocket/messages/{lobby,game}`.
They are created through `.create(...)` factories and sent via
`WebSocketManager`. Both lobby and game messages are produced by
`WebSocketEventBus` from domain events (`domain/events/{lobby,game}`) and
mapped in `messages/{lobby,game}/mapper.py`.

The two families are named differently:

- Domain events: `<Subject><PastTenseVerb>Event` (`UserJoinedEvent`,
  `VoteCastEvent`) under `domain/events`.
- WebSocket messages: `<WireName>Message` (`UserJoinedMessage`,
  `VoteCastMessage`), payloads `*Payload`, under
  `infrastructure/websocket/messages`. The wire `event` is the class name
  without the `Message` suffix.

The wire `event` value (class name without `Message`) is part of the contract.
Class suffixes, base classes and package names are internal and must not
appear on the wire.

Checklist for a new outgoing message:

1. Add a domain event under `domain/events/{lobby,game}` and export it from
   the package `__init__.py`.
2. Add the payload and `<WireName>Message` classes under
   `messages/{lobby,game}`; inherit from `LobbyMessage` or `GameMessage`.
3. Name the class as a noun followed by a past-tense verb plus the `Message`
   suffix; the wire `event` is the name without that suffix.
4. Export it in the package `__init__.py` and update `WebSocketMessage`.
5. Add the mapping in `messages/{lobby,game}/mapper.py` (`to_*_message`) and
   route it in the matching WebSocket event handler.
6. Publish the domain event from the service or use case.
7. Update `docs/API_CONTRACT.md`.
8. Update the Bruno collection if an HTTP endpoint is involved.

Errors: domain exceptions are mapped to HTTP responses in `app/main.py`;
there is no WebSocket error event. Wire `event` names are part of the
contract; never rename them without updating the client and
`docs/API_CONTRACT.md`.

## Code conventions

- Use full type hints and modern syntax: `X | None`, `Self`, `match`,
  `assert_never`.
- Async everywhere: no blocking I/O; use `redis.asyncio` and async
  SQLAlchemy.
- Ruff: 80-character lines, double quotes, isort with `length-sort`; enabled
  rules are `I`, `F`, `FAST`, `E`, `W`, `PERF`, `UP`. Run `make fix` before
  finishing.
- `ty` is the type-checking gate (`make typecheck`). `pyrightconfig.json` is
  present but is not the CI gate.
- Pydantic v2: use `ConfigDict`, `Field(default_factory=...)` and
  `model_dump(by_alias=True)`.
- Errors are split in two families. Business errors inherit from
  `DomainError` (`app/domain/errors/`, suffix `Error`, one file per class).
  The package is grouped into `abstract/` (base classes), `game/`, `lobby/`
  and `other/` (users, auth, avatars). Business errors are returned by
  `presentation.http.errors` with the HTTP status declared on the class.
  Unexpected errors inherit from `DomainException`
  (`app/domain/exceptions/`, suffix `Exception`) and return `500` without
  internal details. Wrap library failures in `DatabaseException`,
  `CacheException`, `StorageException`, `LLMException`, etc.; never leak
  SQLAlchemy/Redis/S3/OpenAI exceptions outward. The set of unexpected
  exceptions is exported as `domain.exceptions.UNEXPECTED_EXCEPTIONS` and
  registered by `presentation.http.errors`; infrastructure adapters import
  these classes from `domain.exceptions`.
- `domain` and `application` use `domain.logging.get_logger`; `infrastructure`
  imports it from there too, so the `Logger` port has a single facade. Do not
  add new `print` calls.
- Naming: modules and functions `snake_case`, classes `PascalCase`, enums
  `StrEnum` with `UPPER_CASE` members.
- Imports resolve from the `app` root (`pythonpath = ["app"]` in pytest). Use
  the existing barrel imports from package `__init__.py` files.
- User-facing messages and logs are in Russian; identifiers and docstrings
  follow the local file style.

## Rules for agents

- Never read, modify or commit `.env` or any secret. Never print tokens.
- Manage dependencies only with `uv add` / `uv remove`. Do not edit
  `uv.lock` by hand and do not use `pip`.
- Before finishing, run:
  `uv run ruff check .`, `uv run ruff format .`, `uv run ty check`,
  `uv run pytest` (or `make all` plus `make test`). Report failures honestly.
- Ask before changing the architecture, public HTTP/WS contracts, the database
  schema, dependencies, services or environment variables, and before large
  refactors.
- Do not disable linters or type checks, do not add unjustified
  `# type: ignore`, and do not weaken tests.
- Keep `docs/API_CONTRACT.md` in sync with the code.
- New code follows Clean Architecture + DDD: dependencies point inward, DTOs
  stay on the boundaries, and new adapters get a port.
