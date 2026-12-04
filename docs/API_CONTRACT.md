Event - сообщение + отрисовка или изменение чего либо
Info - просто сообщение

## HTTP

Лобби и его жизненный цикл управляются через HTTP. WebSocket используется
только для серверных событий и игровых действий.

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

## Веб-сокеты

Входящие сообщения (клиент → сервер) описываются парой **action + payload**.
Исходящие сообщения (сервер → клиент) описываются тройкой
**topic + event + payload**.

Общий вид входящего сообщения:

```json
{
  "topic": "Lobby" | "Game",
  "action": "<action>",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {}
}
```

Общий вид исходящего сообщения:

```json
{
  "topic": "Lobby" | "Game",
  "event": "<event>",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {}
}
```

`timestamp` необязателен: если клиент его не передал, сервер подставит текущее время.

## То, что отправляет клиент серверу

Действия лобби по WebSocket больше не передаются — для них используются
HTTP-ручки. По WebSocket клиент отправляет только игровые действия.

### Игра

Сделать ночной ход

```json
{
  "topic": "Game",
  "action": "RoleAction",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "roomId": "room_id",
    "targetId": "target_id"
  }
}
```

Пропустить речь

```json
{
  "topic": "Game",
  "action": "EndTalk",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "roomId": "room_id"
  }
}
```

Проголосовать

```json
{
  "topic": "Game",
  "action": "Vote",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "roomId": "room_id",
    "targetId": "target_id"
  }
}
```

Выйти из игры

```json
{
  "topic": "Game",
  "action": "Leave",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "roomId": "room_id"
  }
}
```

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

Событие в игре (отрисовка или изменение)

```json
{
  "topic": "Game",
  "event": "Event",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Текст события"
  }
}
```

Информационное сообщение

```json
{
  "topic": "Game",
  "event": "Info",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Текст сообщения"
  }
}
```

Ошибка игры

```json
{
  "topic": "Game",
  "event": "Error",
  "timestamp": "2026-03-18T14:18:57.306565",
  "payload": {
    "text": "Текст ошибки"
  }
}
```

Запрос действия у игрока

```json
{
  "topic": "Game",
  "event": "ActionRequest",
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
  "event": "GameState",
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

## Значения enum'ов

- `Topic`: `Lobby`, `Game`
- `GameAction`: `RoleAction`, `EndTalk`, `Vote`, `Leave`
- `LobbyEvent`: `UserJoined`, `UserLeft`, `UserConnected`, `UserDisconnected`, `UserKicked`, `LobbyDeleted`, `GameStarted`
- `GameEvent`: `GameFinished`, `Event`, `Info`, `Error`, `ActionRequest`, `StageChanged`, `RoleReceived`, `GameState`
- `GameStage`: `DayIntro`, `DayTalk`, `DayVote`, `Night`
- `GameStatus`: `In progress`, `Paused`, `Finished`
- `Team`: `None`, `CitizenTeam`, `MafiaTeam`, `Neutral`
- `Role`: `Citizen`, `MafiaMember`, `Sheriff`, `Doctor`, `MafiaDon`, `Prostitute`, `Maniac`, `DeputySheriff`, `Shapeshifter`
