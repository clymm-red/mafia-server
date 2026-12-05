from typing import Any
from collections.abc import Mapping, Callable

import pytest
from dishka import Scope, Provider, AsyncContainer, make_async_container
from dishka.integrations.fastapi import FastapiProvider

from domain.providers import DomainProvider
from application.providers import ApplicationProvider
from presentation.providers import AuthProvider
from infrastructure.providers import InfrastructureProvider


class MockProvider(Provider):
    """Регистрирует готовые объекты вместо реальных реализаций.

    Провайдер подменяет зависимости по их типам, поэтому в тестах можно
    передавать ``AsyncMock(spec=...)``, фейки или обычные объекты.
    """

    def __init__(self, overrides: Mapping[Any, Any]) -> None:
        super().__init__()
        for dependency_type, value in overrides.items():
            self.provide(
                _value_factory(value),
                provides=dependency_type,
                scope=Scope.APP,
                override=True,
            )


def _value_factory(value: Any) -> Callable[[], Any]:
    def factory() -> Any:
        return value

    return factory


def make_test_container(
    overrides: Mapping[Any, Any] | None = None,
) -> AsyncContainer:
    """Собирает контейнер приложения с подменёнными зависимостями.

    Контейнер нужно использовать как асинхронный контекстный менеджер::

        async with make_test_container({UserRepository: repo}) as container:
            async with container() as request_container:
                use_case = await request_container.get(LoginUseCase)

    ``overrides`` — отображение ``тип зависимости -> объект``. Каждая
    подмена регистрируется в ``Scope.APP``, поэтому один и тот же объект
    доступен всем scope.
    """
    providers: list[Provider] = [
        FastapiProvider(),
        InfrastructureProvider(),
        DomainProvider(),
        ApplicationProvider(),
        AuthProvider(),
    ]
    if overrides:
        providers.append(MockProvider(overrides))

    return make_async_container(*providers)


@pytest.fixture
def container_factory() -> Callable[[Mapping[Any, Any] | None], AsyncContainer]:
    """Фабрика контейнера с mock-провайдерами для unit-тестов."""
    return make_test_container
