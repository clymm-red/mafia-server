"""Архитектурные инварианты: направления зависимостей между слоями."""

import re
from pathlib import Path
from collections.abc import Iterator


APP_DIR = Path(__file__).resolve().parents[2] / "app"

IMPORT_PATTERN = re.compile(r"^\s*(?:from|import)\s+([a-zA-Z0-9_.]+)")

FRAMEWORKS = (
    "boto3",
    "botocore",
    "fastapi",
    "openai",
    "pydantic",
    "redis",
    "sqlalchemy",
    "starlette",
)

# Внутренний слой не должен знать о внешних слоях и о технологиях.
FORBIDDEN_IMPORTS: dict[str, tuple[str, ...]] = {
    "domain": (
        "application",
        "infrastructure",
        "presentation",
        *FRAMEWORKS,
        "dishka",
    ),
    "application": (
        "infrastructure",
        "presentation",
        *FRAMEWORKS,
    ),
    "presentation": ("infrastructure",),
}


def _iter_python_files(layer: str) -> Iterator[Path]:
    for path in (APP_DIR / layer).rglob("*.py"):
        if "__pycache__" not in path.parts:
            yield path


def _violations(layer: str) -> list[str]:
    forbidden = set(FORBIDDEN_IMPORTS[layer])
    found: list[str] = []

    for path in _iter_python_files(layer):
        for number, line in enumerate(path.read_text().splitlines(), start=1):
            match = IMPORT_PATTERN.match(line)
            if match is None:
                continue

            root = match.group(1).split(".")[0]
            if root in forbidden:
                relative = path.relative_to(APP_DIR)
                found.append(f"{relative}:{number}: {line.strip()}")

    return found


def test_domain_does_not_import_outer_layers_or_frameworks() -> None:
    offenders = _violations("domain")
    assert not offenders, (
        "Домен зависит от внешних слоёв/технологий:\n" + "\n".join(offenders)
    )


def test_application_does_not_import_outer_layers_or_frameworks() -> None:
    offenders = _violations("application")
    assert not offenders, (
        "Прикладной слой зависит от внешних слоёв/технологий:\n"
        + "\n".join(offenders)
    )


def test_presentation_does_not_import_infrastructure() -> None:
    offenders = _violations("presentation")
    assert not offenders, (
        "Presentation импортирует инфраструктуру:\n" + "\n".join(offenders)
    )
