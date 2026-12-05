import json
from typing import cast

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient
from starlette.exceptions import HTTPException as StarletteHTTPException

from main import app
from domain.errors import BUSINESS_ERRORS, UserAlreadyExistsError
from domain.exceptions import UNEXPECTED_EXCEPTIONS, DatabaseException
from presentation.http.errors.handlers import (
    GENERIC_ERROR_MESSAGE,
    business_error_handler,
    http_exception_handler,
    request_validation_handler,
    unhandled_exception_handler,
    unexpected_exception_handler,
)


REQUEST = cast(Request, None)


def _body(response: JSONResponse) -> dict[str, str]:
    body: dict[str, str] = json.loads(bytes(response.body))
    return body


def test_every_business_error_has_handler() -> None:
    for error_type in BUSINESS_ERRORS:
        assert error_type in app.exception_handlers


def test_every_infrastructure_error_has_handler() -> None:
    for exception_type in UNEXPECTED_EXCEPTIONS:
        assert exception_type in app.exception_handlers


def test_business_error_payload() -> None:
    response = business_error_handler(REQUEST, UserAlreadyExistsError())

    assert response.status_code == 409
    assert _body(response) == {
        "type": "UserAlreadyExists",
        "message": ("Пользователь с таким именем или email уже существует"),
    }


def test_unexpected_error_hides_message() -> None:
    response = unexpected_exception_handler(
        REQUEST, DatabaseException("secret details")
    )

    assert response.status_code == 500
    assert _body(response) == {
        "type": "Database",
        "message": GENERIC_ERROR_MESSAGE,
    }


def test_request_validation_payload() -> None:
    error = RequestValidationError(
        [
            {
                "loc": ("body", "username"),
                "msg": "Field required",
                "type": "missing",
            }
        ]
    )

    response = request_validation_handler(REQUEST, error)

    assert response.status_code == 422
    body = _body(response)
    assert body["type"] == "RequestValidation"
    assert "username" in body["message"]


def test_http_exception_payload() -> None:
    response = http_exception_handler(
        REQUEST,
        StarletteHTTPException(status_code=404, detail="Not Found"),
    )

    assert response.status_code == 404
    assert _body(response) == {
        "type": "HTTPException",
        "message": "Not Found",
    }


def test_unhandled_error_hides_message() -> None:
    response = unhandled_exception_handler(
        REQUEST, RuntimeError("secret details")
    )

    assert response.status_code == 500
    assert _body(response) == {
        "type": "InternalServerError",
        "message": GENERIC_ERROR_MESSAGE,
    }


def test_unknown_route_uses_uniform_format(client: TestClient) -> None:
    response = client.get("/no-such-route")

    assert response.status_code == 404, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "HTTPException"


def test_invalid_request_body_uses_uniform_format(
    client: TestClient,
) -> None:
    response = client.post("users/register", json={"username": "abc"})

    assert response.status_code == 422, response.text
    body = response.json()
    assert set(body) == {"type", "message"}
    assert body["type"] == "RequestValidation"
