import os
from collections.abc import Iterator

import redis
import pytest
from fastapi.testclient import TestClient

from main import app


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    with TestClient(app, base_url="http://localhost:8000") as c:
        yield c


@pytest.fixture(scope="session")
def redis_client() -> redis.Redis:
    url = os.getenv("REDIS_URL", "redis://localhost:6379")
    return redis.Redis.from_url(url, decode_responses=True)


@pytest.fixture(scope="session")
def players(client: TestClient) -> list[dict[str, str]]:
    """Регистрация и логин пяти игроков.

    Возвращает список {access_token, refresh_token}.
    """
    result: list[dict[str, str]] = []
    for i in range(1, 6):
        username = f"User{i}"
        password = f"Userpwd{i}"

        register_response = client.post(
            "users/register/",
            json={
                "username": username,
                "email": f"user{i}@mafia.local",
                "password": password,
            },
        )
        # 409 — пользователь уже создан в предыдущем прогоне
        assert register_response.status_code in (200, 409), (
            register_response.text
        )
        if register_response.status_code == 200:
            assert register_response.json()["accessToken"]

        response = client.post(
            "users/login/",
            data={"username": username, "password": password},
        )
        assert response.status_code == 200, response.text
        result.append(
            {
                "access_token": response.json()["accessToken"],
                "refresh_token": response.cookies["refreshToken"],
            }
        )
    return result


@pytest.fixture(autouse=True)
def _clean_redis(redis_client: redis.Redis) -> Iterator[None]:
    """Изоляция интеграционных тестов: лобби/активные игроки живут в Redis
    (TTL 20 мин), поэтому чистим до и после каждого теста."""
    redis_client.flushall()
    yield
    redis_client.flushall()
