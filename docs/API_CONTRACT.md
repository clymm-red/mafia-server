Event - сообщение + отрисовка или изменение чего либо
RoleTurnStarted / RoleTurnEnded - начало и конец хода роли
RoleActionResultSent - результат ночного действия роли

## HTTP

Лобби и его жизненный цикл управляются через HTTP. WebSocket используется
только для серверных событий и игровых действий.

### Аутентификация

`POST /users/register` — регистрация. Если username или email уже заняты,
возвращается `409`.

`POST /users/login` — вход по `username` и `password`. При неверных данных
возвращается `401`.

`POST /users/refresh` — обновление пары токенов по cookie `refreshToken`.
Без cookie или с невалидным/просроченным токеном — `401`.

`POST /users/logout` — очищает cookie с токенами.

`GET /users/me` — профиль текущего пользователя (требует токен).

`GET /users/room` — активная комната пользователя (`roomId`, `isLobby`) или
`null`, если пользователь ни в лобби, ни в игре.

### Пользователи и аватары

`GET /users/{user_id}/avatar` — публичный, не требует авторизации. Отдаёт
файл аватара с `Content-Type` из метаданных. Если аватара нет — `404`.
Поддерживает `ETag` и `Cache-Control: public, max-age=300`.

`GET /users/avatar` — аватар текущего пользователя (требует токен).

`POST /users/avatar` — загрузка аватара текущего пользователя
(`multipart/form-data`, поле `file`, требует токен).

В ответах пользователя (`GET /users/me`, участники лобби) есть поле
`avatarUrl`:

```json
{
  "id": "user_id",
  "name": "username",
  "email": "user@example.com",
  "avatarUrl": "/users/user_id/avatar"
}
```

### Лобби

Создать лобби

`POST /lobbies/`

```json
{
  "maxPlayers": 5
}
```

Получить список лобби или одно лобби

`GET /lobbies/`, `GET /lobbies/{lobby_id}`

Войти в лобби

`POST /lobbies/{lobby_id}/join`

Выйти из лобби

`POST /lobbies/{lobby_id}/leave`

Если выходит создатель, лобби удаляется, а всем участникам приходит
событие `LobbyDeleted`.

Начать игру (только создатель; все участники должны быть подключены по WS)

`POST /lobbies/{lobby_id}/start`

```json
{
  "roleSet": ["MafiaMember", "Citizen", "Doctor"]
}
```

Ответ:

```json
{
  "gameId": "lobby_id"
}
```

Кикнуть участника (только создатель лобби)

`POST /lobbies/{lobby_id}/kick`

```json
{
  "targetId": "user_id"
}
```

Ответ:

```json
{
  "userId": "user_id"
}
```

Кикнутый игрок удаляется из лобби, все подключённые участники получают
событие `UserKicked`, после чего WebSocket кикнутого закрывается.

### Игра

Игровые действия выполняются через HTTP. `game_id` совпадает с `roomId`
WebSocket-подключения.

Ночной ход (только в стадии `Night`)

`POST /games/{game_id}/role-action`

```json
{
  "targetId": "user_id"
}
```

Голосование (только в стадии `DayVote`)

`POST /games/{game_id}/vote`

```json
{
  "targetId": "user_id"
}
```

Завершить речь (в стадиях `DayIntro` и `DayTalk`)

`POST /games/{game_id}/end-talk`

Выйти из игры; WebSocket пользователя закрывается

`POST /games/{game_id}/leave`

Все ручки требуют авторизацию и возвращают `204 No Content`. Ошибки
возвращаются в едином формате (см. «Ошибки HTTP»): `403` — действие
запрещено, `404` — игра или участник не найдены, `409` — действие
недоступно на текущей стадии.

### Ошибки HTTP

Любая ошибка HTTP API имеет строго одинаковый формат:

```json
{
  "type": "UserAlreadyExists",
  "message": "Пользователь с таким именем или email уже существует"
}
```

`type` — имя класса бизнес-ошибки без суффикса `Error`.

| Категория | HTTP | Пример `type` |
|---|---:|---|
| `InvalidActionError` | 400 | `CannotKickLobbyAdmin`, `GameTargetRequired` |
| `AuthenticationError` | 401 | `InvalidCredentials`, `InvalidToken`, `MissingToken` |
| `PermissionDeniedError` | 403 | `NotLobbyAdmin`, `PlayerDisabled` |
| `ModelNotFoundError` | 404 | `LobbyNotFound`, `GameNotFound`, `AvatarNotFound` |
| `ModelAlreadyExistsError` | 409 | `UserAlreadyExists`, `UserAlreadyInLobby` |
| `ConflictError` | 409 | `LobbyFull`, `LobbyNotReady`, `UnexpectedGameStage` |
| `InputValidationError` | 422 | `InvalidUsername`, `InvalidEmail`, `InvalidRoleSet` |
| `RequestValidation` | 422 | ошибка валидации тела запроса |
| непредвиденная ошибка | 500 | `Database`, `Cache`, `Storage`, `InternalServerError` |

Непредвиденные ошибки не раскрывают внутренние детали: в `message`
возвращается `Внутренняя ошибка сервера`.

## Веб-сокеты

WebSocket используется только для серверных событий (сервер → клиент).
Клиент отправляет игровые действия через HTTP.

Общий вид исходящего сообщения:

```json
{
  "topic": "Lobby" | "Game",
  "event": "<event>",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {}
}
```

`timestamp` необязателен: если он не передан, сервер подставит текущее
время. Имя `event` совпадает с именем класса события и строится по схеме
«существительное + глагол в прошедшем времени».

## То, что отправляет сервер клиенту

`actor_id` в исходящих сообщениях не передаётся: сервер берёт его из
аутентифицированного подключения.

### Лобби

`UserJoined` / `UserLeft` отражают изменение состава лобби (HTTP join/leave),
`UserKicked` — принудительное удаление участника админом,
`UserConnected` / `UserDisconnected` — состояние WebSocket-соединения.

Вход пользователя в лобби

```json
{
  "topic": "Lobby",
  "event": "UserJoined",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "id": "user_id",
    "name": "username"
  }
}
```

Выход пользователя из лобби

```json
{
  "topic": "Lobby",
  "event": "UserLeft",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "id": "user_id",
    "name": "username"
  }
}
```

Кик пользователя из лобби

```json
{
  "topic": "Lobby",
  "event": "UserKicked",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "userId": "user_id"
  }
}
```

Подключение пользователя к WebSocket

```json
{
  "topic": "Lobby",
  "event": "UserConnected",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "id": "user_id",
    "name": "username"
  }
}
```

Отключение пользователя от WebSocket

```json
{
  "topic": "Lobby",
  "event": "UserDisconnected",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "id": "user_id",
    "name": "username"
  }
}
```

Удаление лобби (например, создатель вышел)

```json
{
  "topic": "Lobby",
  "event": "LobbyDeleted",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "id": "lobby_id"
  }
}
```

Событие также приходит всем подключённым участникам, если лобби истекает
по TTL (20 минут с момента создания или последнего входа в лобби).

Ошибки лобби возвращаются по HTTP; отдельного WS-события `Lobby` / `Error`
нет.

Начало игры (сигнал лобби перейти в игру)

```json
{
  "topic": "Lobby",
  "event": "GameStarted",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Игра началась"
  }
}
```

### Игра

Конец игры

```json
{
  "topic": "Game",
  "event": "GameFinished",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Игра окончилась победой MafiaTeam"
  }
}
```

Начало речи игрока

```json
{
  "topic": "Game",
  "event": "TalkStarted",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Говорит игрок username",
    "player": {
      "id": "user_id",
      "name": "username"
    }
  }
}
```

Конец речи игрока

```json
{
  "topic": "Game",
  "event": "TalkEnded",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Игрок username закончил говорить",
    "player": {
      "id": "user_id",
      "name": "username"
    }
  }
}
```

Итоги ночи (общий и персональный)

```json
{
  "topic": "Game",
  "event": "NightEnded",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Ночью выбыли: username",
    "deadPlayers": [
      {
        "id": "user_id",
        "name": "username"
      }
    ]
  }
}
```

Начало голосования игрока

```json
{
  "topic": "Game",
  "event": "VoteStarted",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Голосует игрок username",
    "player": {
      "id": "user_id",
      "name": "username"
    }
  }
}
```

Голос игрока

```json
{
  "topic": "Game",
  "event": "VoteCast",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Игрок username проголосовал за target",
    "player": {
      "id": "user_id",
      "name": "username"
    },
    "target": {
      "id": "target_id",
      "name": "target"
    }
  }
}
```

Оглашение кандидатов на выбытие

```json
{
  "topic": "Game",
  "event": "VoteCandidatesAnnounced",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Кандидаты на выбытие: username, target",
    "candidates": [
      {
        "id": "user_id",
        "name": "username"
      },
      {
        "id": "target_id",
        "name": "target"
      }
    ]
  }
}
```

Город не определился с кандидатом

```json
{
  "topic": "Game",
  "event": "LynchSkipped",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Город не определился с кандидатом на выбытие"
  }
}
```

Игрок выбыл по итогам голосования (общий и персональный)

```json
{
  "topic": "Game",
  "event": "PlayerLynched",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Игрок username выбыл из игры",
    "player": {
      "id": "user_id",
      "name": "username"
    }
  }
}
```

Начало хода роли

```json
{
  "topic": "Game",
  "event": "RoleTurnStarted",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Роль начинает свой ход"
  }
}
```

Конец хода роли

```json
{
  "topic": "Game",
  "event": "RoleTurnEnded",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Роль завершила свой ход и засыпает"
  }
}
```

Результат ночного действия роли (только актёрам роли)

```json
{
  "topic": "Game",
  "event": "RoleActionResultSent",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Результат проверки: True"
  }
}
```

Запрос действия у игрока

```json
{
  "topic": "Game",
  "event": "GameActionRequested",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Выберите игрока",
    "timeout": 30
  }
}
```

Новая стадия игры

```json
{
  "topic": "Game",
  "event": "StageChanged",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "newStage": "Night",
    "text": "Город засыпает"
  }
}
```

Получение роли игроком

```json
{
  "topic": "Game",
  "event": "RoleReceived",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Ваша роль",
    "role": "Sheriff"
  }
}
```

Состояние игры

```json
{
  "topic": "Game",
  "event": "GameStateSent",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "id": "game_id",
    "players": [
      {
        "id": "user_id",
        "name": "username",
        "email": "user@example.com",
        "isAlive": true
      }
    ],
    "admin": {
      "id": "admin_id",
      "name": "admin",
      "email": "admin@example.com",
      "isAlive": true
    },
    "startDate": "2026-03-18T14:18:57.306565",
    "assignedRole": "Citizen",
    "winnerTeam": null,
    "gameStatus": "In progress",
    "gameStage": "Night",
    "finishDate": null,
    "roundCount": 1
  }
}
```

## Значения enum'ов и имена событий

- События лобби: `UserJoined`, `UserLeft`, `UserConnected`, `UserDisconnected`, `UserKicked`, `LobbyDeleted`, `GameStarted`
- События игры: `GameFinished`, `TalkStarted`, `TalkEnded`, `NightEnded`, `VoteStarted`, `VoteCast`, `VoteCandidatesAnnounced`, `LynchSkipped`, `PlayerLynched`, `RoleTurnStarted`, `RoleTurnEnded`, `RoleActionResultSent`, `GameActionRequested`, `StageChanged`, `RoleReceived`, `GameStateSent`
- `GameStage`: `DayIntro`, `DayTalk`, `DayVote`, `Night`
- `GameStatus`: `In progress`, `Paused`, `Finished`
- `Team`: `None`, `CitizenTeam`, `MafiaTeam`, `Neutral`
- `Role`: `Citizen`, `MafiaMember`, `Sheriff`, `Doctor`, `MafiaDon`, `Prostitute`, `Maniac`, `DeputySheriff`, `Shapeshifter`
