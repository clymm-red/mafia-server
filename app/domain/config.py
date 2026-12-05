from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class JWTSettings:
    """Настройки подписи JWT, полученные из окружения."""

    secret_key: str
    algorithm: str
